const express = require('express');
const { v4: uuidv4 } = require('uuid');
const pool = require('../config/database');
const { authMiddleware } = require('../middleware/auth');

const router = express.Router();

router.post('/', authMiddleware, async (req, res) => {
  try {
    const { questionId, submittedAnswer, timeTakenSeconds } = req.body;
    const studentId = req.user.id;

    if (!questionId || submittedAnswer === undefined) {
      return res.status(400).json({ error: 'Missing required fields' });
    }

    const questionQuery = `
      SELECT id, question_type FROM questions WHERE id = $1
    `;
    const questionResult = await pool.query(questionQuery, [questionId]);

    if (questionResult.rows.length === 0) {
      return res.status(404).json({ error: 'Question not found' });
    }

    const question = questionResult.rows[0];

    let isCorrect = false;
    let score = 0;

    if (question.question_type === 'multiple_choice') {
      const optionQuery = `
        SELECT id, is_correct FROM question_options WHERE id = $1
      `;
      const optionResult = await pool.query(optionQuery, [submittedAnswer]);

      if (optionResult.rows.length > 0) {
        isCorrect = optionResult.rows[0].is_correct;
        score = isCorrect ? 1 : 0;
      }
    } else if (question.question_type === 'short_answer') {
      const correctAnswerQuery = `
        SELECT correct_answer FROM questions WHERE id = $1
      `;
      const correctAnswerResult = await pool.query(correctAnswerQuery, [questionId]);

      if (correctAnswerResult.rows.length > 0) {
        const correctAnswer = correctAnswerResult.rows[0].correct_answer;
        isCorrect = submittedAnswer.toLowerCase().trim() === correctAnswer.toLowerCase().trim();
        score = isCorrect ? 1 : 0;
      }
    } else {
      score = 0;
    }

    const submissionId = uuidv4();
    const insertQuery = `
      INSERT INTO question_submissions 
      (id, student_id, question_id, submitted_answer, is_correct, time_taken_seconds, score, marked_at)
      VALUES ($1, $2, $3, $4, $5, $6, $7, CURRENT_TIMESTAMP)
      RETURNING id, is_correct, score
    `;

    const result = await pool.query(insertQuery, [
      submissionId,
      studentId,
      questionId,
      submittedAnswer,
      isCorrect,
      timeTakenSeconds || null,
      score,
    ]);

    res.status(201).json(result.rows[0]);
  } catch (err) {
    console.error('Create submission error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

router.get('/:id', authMiddleware, async (req, res) => {
  try {
    const { id } = req.params;

    const query = `
      SELECT id, student_id, question_id, submitted_answer, is_correct, score, feedback, submitted_at
      FROM question_submissions
      WHERE id = $1
    `;

    const result = await pool.query(query, [id]);

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Submission not found' });
    }

    res.json(result.rows[0]);
  } catch (err) {
    console.error('Get submission error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

router.get('/student/:studentId', authMiddleware, async (req, res) => {
  try {
    const { studentId } = req.params;
    const { limit = 20, offset = 0 } = req.query;

    if (req.user.id !== studentId && req.user.user_type !== 'teacher') {
      return res.status(403).json({ error: 'Access denied' });
    }

    const query = `
      SELECT id, student_id, question_id, is_correct, score, submitted_at
      FROM question_submissions
      WHERE student_id = $1
      ORDER BY submitted_at DESC
      LIMIT $2 OFFSET $3
    `;

    const result = await pool.query(query, [studentId, limit, offset]);
    res.json(result.rows);
  } catch (err) {
    console.error('Get student submissions error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

module.exports = router;
