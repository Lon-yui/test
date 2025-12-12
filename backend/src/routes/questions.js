const express = require('express');
const { v4: uuidv4 } = require('uuid');
const pool = require('../config/database');
const { authMiddleware, requireRole } = require('../middleware/auth');

const router = express.Router();

router.get('/', async (req, res) => {
  try {
    const { topicId, difficulty, limit = 10, offset = 0 } = req.query;

    let query = 'SELECT id, topic_id, question_text, question_type, difficulty, marks FROM questions WHERE 1=1';
    const params = [];

    if (topicId) {
      query += ' AND topic_id = $' + (params.length + 1);
      params.push(topicId);
    }

    if (difficulty) {
      query += ' AND difficulty = $' + (params.length + 1);
      params.push(difficulty);
    }

    query += ` ORDER BY created_at DESC LIMIT $${params.length + 1} OFFSET $${params.length + 2}`;
    params.push(limit, offset);

    const result = await pool.query(query, params);
    res.json(result.rows);
  } catch (err) {
    console.error('Get questions error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

router.get('/:id', async (req, res) => {
  try {
    const { id } = req.params;

    const questionQuery = `
      SELECT id, topic_id, question_text, question_type, difficulty, explanation, marks
      FROM questions
      WHERE id = $1
    `;
    const questionResult = await pool.query(questionQuery, [id]);

    if (questionResult.rows.length === 0) {
      return res.status(404).json({ error: 'Question not found' });
    }

    const question = questionResult.rows[0];

    if (question.question_type === 'multiple_choice') {
      const optionsQuery = `
        SELECT id, option_text, option_order
        FROM question_options
        WHERE question_id = $1
        ORDER BY option_order
      `;
      const optionsResult = await pool.query(optionsQuery, [id]);
      question.options = optionsResult.rows;
    }

    res.json(question);
  } catch (err) {
    console.error('Get question error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

router.post('/', authMiddleware, requireRole(['teacher', 'admin']), async (req, res) => {
  try {
    const {
      topicId,
      questionText,
      questionType,
      difficulty,
      explanation,
      marks = 1,
      options = [],
    } = req.body;

    if (!topicId || !questionText || !questionType || !difficulty) {
      return res.status(400).json({ error: 'Missing required fields' });
    }

    const questionId = uuidv4();

    const insertQuery = `
      INSERT INTO questions (id, topic_id, question_text, question_type, difficulty, explanation, marks, created_by_id)
      VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
      RETURNING id, topic_id, question_text, question_type, difficulty
    `;

    const result = await pool.query(insertQuery, [
      questionId,
      topicId,
      questionText,
      questionType,
      difficulty,
      explanation,
      marks,
      req.user.id,
    ]);

    const question = result.rows[0];

    if (questionType === 'multiple_choice' && options.length > 0) {
      const optionsInsertQuery = `
        INSERT INTO question_options (id, question_id, option_text, option_order, is_correct)
        VALUES ${options.map((_, i) => `($${i * 4 + 1}, $${i * 4 + 2}, $${i * 4 + 3}, $${i * 4 + 4})`).join(',')}
      `;

      const optionsParams = [];
      options.forEach((opt, i) => {
        optionsParams.push(uuidv4(), questionId, opt.text, opt.order, opt.isCorrect);
      });

      await pool.query(optionsInsertQuery, optionsParams);
      question.options = options;
    }

    res.status(201).json(question);
  } catch (err) {
    console.error('Create question error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

module.exports = router;
