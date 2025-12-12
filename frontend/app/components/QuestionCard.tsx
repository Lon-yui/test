'use client';

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { CheckIcon, XMarkIcon } from '@heroicons/react/24/solid';
import { attemptsAPI } from '../utils/api';
import toast from 'react-hot-toast';

interface Question {
  id: number;
  question_text: string;
  question_type: 'multiple_choice' | 'short_answer' | 'essay';
  options?: Record<string, string>;
  subject: string;
  topic: string;
  difficulty_level: string;
}

interface QuestionCardProps {
  question: Question;
  onAnswerSubmit?: (result: any) => void;
  showResult?: boolean;
  userAnswer?: string;
  isCorrect?: boolean;
}

export default function QuestionCard({ 
  question, 
  onAnswerSubmit, 
  showResult = false,
  userAnswer,
  isCorrect 
}: QuestionCardProps) {
  const [selectedAnswer, setSelectedAnswer] = useState<string>('');
  const [textAnswer, setTextAnswer] = useState<string>('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async () => {
    if (!selectedAnswer && !textAnswer.trim()) {
      toast.error('Please provide an answer');
      return;
    }

    setIsSubmitting(true);
    try {
      const answer = selectedAnswer || textAnswer;
      const response = await attemptsAPI.submitAttempt({
        question_id: question.id,
        user_answer: answer,
        time_taken: 120 // This would be calculated from timer
      });

      toast.success('Answer submitted!');
      onAnswerSubmit?.(response.data);
    } catch (error: any) {
      toast.error('Failed to submit answer');
      console.error('Error submitting answer:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const renderQuestion = () => {
    switch (question.question_type) {
      case 'multiple_choice':
        return (
          <div className="space-y-3">
            {question.options && Object.entries(question.options).map(([key, value]) => (
              <label 
                key={key}
                className={`flex items-center p-4 rounded-lg border-2 cursor-pointer transition-colors ${
                  showResult
                    ? key === userAnswer
                      ? isCorrect
                        ? 'border-green-500 bg-green-50'
                        : 'border-red-500 bg-red-50'
                      : key === question.correct_answer
                        ? 'border-green-500 bg-green-50'
                        : 'border-gray-200 bg-gray-50'
                    : selectedAnswer === key
                      ? 'border-primary-500 bg-primary-50'
                      : 'border-gray-200 hover:border-primary-300'
                }`}
              >
                <input
                  type="radio"
                  name={`question-${question.id}`}
                  value={key}
                  checked={selectedAnswer === key}
                  onChange={(e) => setSelectedAnswer(e.target.value)}
                  disabled={showResult}
                  className="mr-3 h-4 w-4 text-primary-600"
                />
                <span className="flex-1">
                  <span className="font-medium text-gray-700">{key}.</span> {value}
                </span>
                {showResult && key === question.correct_answer && (
                  <CheckIcon className="h-5 w-5 text-green-500" />
                )}
                {showResult && key === userAnswer && !isCorrect && (
                  <XMarkIcon className="h-5 w-5 text-red-500" />
                )}
              </label>
            ))}
          </div>
        );

      case 'short_answer':
      case 'essay':
        return (
          <div className="space-y-3">
            <textarea
              value={textAnswer}
              onChange={(e) => setTextAnswer(e.target.value)}
              placeholder="Type your answer here..."
              disabled={showResult}
              className={`w-full p-4 border rounded-lg resize-none ${
                showResult
                  ? isCorrect
                    ? 'border-green-500 bg-green-50'
                    : 'border-red-500 bg-red-50'
                  : 'border-gray-300 focus:border-primary-500 focus:ring-2 focus:ring-primary-200'
              } ${question.question_type === 'essay' ? 'h-32' : 'h-20'}`}
            />
            {showResult && (
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <h4 className="font-medium text-blue-900 mb-2">Expected Answer:</h4>
                <p className="text-blue-800">{question.correct_answer}</p>
              </div>
            )}
          </div>
        );

      default:
        return <div>Unsupported question type</div>;
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-xl shadow-lg p-6 border border-gray-200"
    >
      {/* Question Header */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            question.difficulty_level === 'beginner' ? 'bg-green-100 text-green-700' :
            question.difficulty_level === 'intermediate' ? 'bg-yellow-100 text-yellow-700' :
            question.difficulty_level === 'advanced' ? 'bg-orange-100 text-orange-700' :
            'bg-red-100 text-red-700'
          }`}>
            {question.difficulty_level}
          </span>
          <div className="text-sm text-gray-500">
            <span className="font-medium">{question.subject}</span> • {question.topic}
          </div>
        </div>
      </div>

      {/* Question Text */}
      <div className="mb-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">
          {question.question_text}
        </h3>
      </div>

      {/* Answer Options */}
      {renderQuestion()}

      {/* Submit Button */}
      {!showResult && (
        <div className="mt-6 flex justify-end">
          <button
            onClick={handleSubmit}
            disabled={isSubmitting || (!selectedAnswer && !textAnswer.trim())}
            className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isSubmitting ? 'Submitting...' : 'Submit Answer'}
          </button>
        </div>
      )}

      {/* Feedback Section */}
      {showResult && (
        <div className="mt-6 space-y-4">
          <div className={`p-4 rounded-lg ${
            isCorrect ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'
          }`}>
            <div className="flex items-center mb-2">
              {isCorrect ? (
                <CheckIcon className="h-5 w-5 text-green-500 mr-2" />
              ) : (
                <XMarkIcon className="h-5 w-5 text-red-500 mr-2" />
              )}
              <span className={`font-medium ${
                isCorrect ? 'text-green-800' : 'text-red-800'
              }`}>
                {isCorrect ? 'Correct!' : 'Incorrect'}
              </span>
            </div>
            <p className="text-gray-700">
              Your answer has been automatically graded by our AI system.
            </p>
          </div>

          {question.explanation && (
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h4 className="font-medium text-blue-900 mb-2">Explanation:</h4>
              <p className="text-blue-800">{question.explanation}</p>
            </div>
          )}
        </div>
      )}
    </motion.div>
  );
}
