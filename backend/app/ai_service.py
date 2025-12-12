"""
AI service for question generation and auto-marking using OpenAI
"""

import openai
import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("OpenAI API key not found. AI features will be limited.")
            self.client = None
        else:
            self.client = openai.OpenAI(api_key=self.api_key)
    
    async def generate_questions(
        self,
        subject: str,
        topic: str,
        question_type: str,
        difficulty_level: str,
        question_count: int = 1,
        additional_context: Optional[str] = None,
        grade_level: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate AI-powered questions using OpenAI GPT
        """
        if not self.client:
            # Fallback to template-based generation if OpenAI is not available
            return self._generate_template_questions(subject, topic, question_type, difficulty_level, question_count)
        
        try:
            prompt = self._build_question_generation_prompt(
                subject, topic, question_type, difficulty_level, question_count, additional_context, grade_level
            )
            
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert educational content generator. Generate high-quality, curriculum-aligned questions for Hong Kong students."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            return self._parse_ai_response(content, question_type)
            
        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            # Fallback to template generation
            return self._generate_template_questions(subject, topic, question_type, difficulty_level, question_count)
    
    def _build_question_generation_prompt(
        self,
        subject: str,
        topic: str,
        question_type: str,
        difficulty_level: str,
        question_count: int,
        additional_context: Optional[str] = None,
        grade_level: Optional[int] = None
    ) -> str:
        """Build the prompt for question generation"""
        
        grade_context = f" (Grade {grade_level})" if grade_level else ""
        context_text = f"\nAdditional context: {additional_context}" if additional_context else ""
        
        return f"""
        Generate {question_count} {question_type} questions about {topic} in {subject} at {difficulty_level} level{grade_context}.
        
        Requirements:
        - Questions should be appropriate for Hong Kong curriculum standards
        - Match the specified difficulty level
        - Be engaging and educationally valuable
        - Include clear, unambiguous correct answers
        - For multiple choice: provide 4 options (A, B, C, D)
        - Include detailed explanations for answers
        - Question format should be engaging and clear
        
        Question types supported:
        - multiple_choice: Multiple choice with 4 options
        - short_answer: Brief answer questions
        - essay: Extended response questions
        - fill_blank: Fill in the blanks
        - true_false: True or False questions
        
        Return the response as a JSON array with the following structure:
        [
          {{
            "question_text": "The actual question",
            "correct_answer": "The correct answer",
            "explanation": "Detailed explanation of the correct answer",
            "options": {{"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}} // Only for multiple_choice
          }}
        ]
        {context_text}
        """
    
    def _parse_ai_response(self, content: str, question_type: str) -> List[Dict[str, Any]]:
        """Parse the AI response into a list of questions"""
        try:
            # Try to extract JSON from the response
            import re
            
            # Look for JSON array in the response
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
            
            # If no JSON found, try to parse the entire content
            return json.loads(content)
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.error(f"AI response: {content}")
            return []
    
    def _generate_template_questions(
        self,
        subject: str,
        topic: str,
        question_type: str,
        difficulty_level: str,
        question_count: int
    ) -> List[Dict[str, Any]]:
        """Fallback question generation using templates"""
        
        templates = {
            "multiple_choice": [
                {
                    "question_text": f"What is the main concept of {topic} in {subject}?",
                    "correct_answer": "A",
                    "explanation": f"This question tests understanding of {topic} fundamentals.",
                    "options": {"A": "Basic concept", "B": "Advanced concept", "C": "Complex concept", "D": "Advanced concept"}
                },
                {
                    "question_text": f"Which of the following best describes {topic}?",
                    "correct_answer": "B",
                    "explanation": f"Understanding {topic} requires knowledge of key principles.",
                    "options": {"A": "Incorrect option A", "B": "Correct option B", "C": "Incorrect option C", "D": "Incorrect option D"}
                }
            ],
            "short_answer": [
                {
                    "question_text": f"Explain the key principle of {topic} in your own words.",
                    "correct_answer": "Student should demonstrate understanding of main concepts.",
                    "explanation": f"Key points for {topic} include main principles and applications."
                }
            ]
        }
        
        question_template = templates.get(question_type, templates["multiple_choice"])
        return question_template[:question_count]
    
    async def auto_mark_answer(
        self,
        question_text: str,
        correct_answer: str,
        user_answer: str,
        question_type: str,
        subject: str,
        topic: str
    ) -> Dict[str, Any]:
        """
        Auto-mark a user's answer using AI
        """
        if not self.client:
            # Simple rule-based marking as fallback
            return self._rule_based_marking(correct_answer, user_answer, question_type)
        
        try:
            prompt = f"""
            You are an expert educational assessor. Mark the following answer and provide detailed feedback.
            
            Question: {question_text}
            Subject: {subject}
            Topic: {topic}
            Question Type: {question_type}
            Correct Answer: {correct_answer}
            Student Answer: {user_answer}
            
            Provide your assessment in the following JSON format:
            {{
                "is_correct": true/false,
                "score": 0.0-1.0,
                "feedback": "Brief feedback on the answer",
                "detailed_feedback": "Detailed explanation of why the answer is correct/incorrect",
                "areas_for_improvement": ["specific areas where the student can improve"]
            }}
            
            Be fair but accurate in your assessment. Consider partial credit where appropriate.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert educational assessor. Provide fair, accurate, and constructive feedback to students."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            return self._parse_marking_response(content)
            
        except Exception as e:
            logger.error(f"Error in auto-marking: {e}")
            return self._rule_based_marking(correct_answer, user_answer, question_type)
    
    def _parse_marking_response(self, content: str) -> Dict[str, Any]:
        """Parse the AI marking response"""
        try:
            import re
            
            # Look for JSON object in the response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
            
            return self._fallback_marking_result()
            
        except json.JSONDecodeError:
            return self._fallback_marking_result()
    
    def _rule_based_marking(
        self,
        correct_answer: str,
        user_answer: str,
        question_type: str
    ) -> Dict[str, Any]:
        """Simple rule-based marking as fallback"""
        
        user_answer_lower = user_answer.lower().strip()
        correct_answer_lower = correct_answer.lower().strip()
        
        is_correct = False
        
        if question_type == "multiple_choice":
            is_correct = user_answer_lower == correct_answer_lower
        elif question_type == "true_false":
            is_correct = user_answer_lower == correct_answer_lower
        elif question_type == "short_answer":
            # Simple keyword matching for short answers
            correct_keywords = set(correct_answer_lower.split())
            user_keywords = set(user_answer_lower.split())
            common_keywords = correct_keywords.intersection(user_keywords)
            is_correct = len(common_keywords) >= max(1, len(correct_keywords) * 0.6)
        else:
            # Default: exact match for other types
            is_correct = user_answer_lower == correct_answer_lower
        
        return {
            "is_correct": is_correct,
            "score": 1.0 if is_correct else 0.0,
            "feedback": "Correct!" if is_correct else "Incorrect. Please review the concept and try again.",
            "detailed_feedback": "Your answer matches the expected response." if is_correct else "Your answer does not match the expected response. Please review the topic.",
            "areas_for_improvement": ["Review the topic material", "Practice more questions on this concept"]
        }
    
    def _fallback_marking_result(self) -> Dict[str, Any]:
        """Fallback marking result when AI fails"""
        return {
            "is_correct": False,
            "score": 0.0,
            "feedback": "Unable to assess answer automatically.",
            "detailed_feedback": "Please contact your teacher for manual assessment.",
            "areas_for_improvement": ["Seek teacher guidance", "Review the topic material"]
        }
    
    async def generate_personalized_recommendations(
        self,
        user_performance_data: Dict[str, Any],
        subject: str
    ) -> List[Dict[str, Any]]:
        """
        Generate personalized learning recommendations based on performance data
        """
        if not self.client:
            return self._generate_simple_recommendations(user_performance_data, subject)
        
        try:
            prompt = f"""
            Based on the following student performance data, provide personalized learning recommendations.
            
            Performance Data: {json.dumps(user_performance_data, indent=2)}
            Subject: {subject}
            
            Generate 3-5 specific, actionable recommendations to help the student improve.
            Consider the student's strengths, weaknesses, and learning patterns.
            
            Return as JSON array:
            [
                {{
                    "type": "study_focus|question_practice|concept_review",
                    "priority": "high|medium|low",
                    "recommendation": "Specific recommendation text",
                    "expected_benefit": "What the student should gain from this"
                }}
            ]
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert educational advisor. Provide personalized, actionable recommendations for student improvement."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            import re
            
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
            
            return self._generate_simple_recommendations(user_performance_data, subject)
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return self._generate_simple_recommendations(user_performance_data, subject)
    
    def _generate_simple_recommendations(
        self,
        user_performance_data: Dict[str, Any],
        subject: str
    ) -> List[Dict[str, Any]]:
        """Generate simple recommendations as fallback"""
        
        return [
            {
                "type": "question_practice",
                "priority": "high",
                "recommendation": f"Practice more questions in {subject} to improve your understanding.",
                "expected_benefit": "Improved familiarity with question formats and concepts"
            },
            {
                "type": "concept_review",
                "priority": "medium",
                "recommendation": "Review fundamental concepts before attempting advanced problems.",
                "expected_benefit": "Stronger foundation for complex topics"
            },
            {
                "type": "study_focus",
                "priority": "medium",
                "recommendation": "Focus on areas where you have difficulty.",
                "expected_benefit": "Targeted improvement in weak areas"
            }
        ]

# Global AI service instance
ai_service = AIService()