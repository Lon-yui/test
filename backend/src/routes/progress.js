const express = require('express');
const pool = require('../config/database');
const { authMiddleware } = require('../middleware/auth');

const router = express.Router();

router.get('/student/:studentId', authMiddleware, async (req, res) => {
  try {
    const { studentId } = req.params;

    if (req.user.id !== studentId && req.user.user_type !== 'teacher') {
      return res.status(403).json({ error: 'Access denied' });
    }

    const query = `
      SELECT 
        stp.id,
        stp.student_id,
        stp.topic_id,
        t.name as topic_name,
        t.subject_id,
        s.name as subject_name,
        stp.questions_attempted,
        stp.questions_correct,
        stp.mastery_level,
        stp.last_attempted_at,
        stp.first_attempted_at
      FROM student_topic_progress stp
      JOIN topics t ON stp.topic_id = t.id
      JOIN subjects s ON t.subject_id = s.id
      WHERE stp.student_id = $1
      ORDER BY stp.mastery_level DESC
    `;

    const result = await pool.query(query, [studentId]);
    res.json(result.rows);
  } catch (err) {
    console.error('Get progress error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

router.get('/student/:studentId/topic/:topicId', authMiddleware, async (req, res) => {
  try {
    const { studentId, topicId } = req.params;

    if (req.user.id !== studentId && req.user.user_type !== 'teacher') {
      return res.status(403).json({ error: 'Access denied' });
    }

    const query = `
      SELECT 
        id,
        student_id,
        topic_id,
        questions_attempted,
        questions_correct,
        mastery_level,
        last_attempted_at,
        first_attempted_at
      FROM student_topic_progress
      WHERE student_id = $1 AND topic_id = $2
    `;

    const result = await pool.query(query, [studentId, topicId]);

    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Progress record not found' });
    }

    res.json(result.rows[0]);
  } catch (err) {
    console.error('Get topic progress error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

router.get('/student/:studentId/summary', authMiddleware, async (req, res) => {
  try {
    const { studentId } = req.params;

    if (req.user.id !== studentId && req.user.user_type !== 'teacher') {
      return res.status(403).json({ error: 'Access denied' });
    }

    const summaryQuery = `
      SELECT 
        COUNT(DISTINCT topic_id) as topics_studied,
        SUM(questions_attempted) as total_questions_attempted,
        SUM(questions_correct) as total_questions_correct,
        ROUND(AVG(mastery_level), 2) as average_mastery_level,
        MAX(last_attempted_at) as last_activity_at
      FROM student_topic_progress
      WHERE student_id = $1
    `;

    const statsQuery = `
      SELECT 
        COUNT(*) as total_submissions,
        SUM(CASE WHEN is_correct THEN 1 ELSE 0 END) as correct_answers,
        ROUND(SUM(CASE WHEN is_correct THEN 1 ELSE 0 END)::numeric / COUNT(*) * 100, 2) as accuracy_percentage
      FROM question_submissions
      WHERE student_id = $1
    `;

    const summaryResult = await pool.query(summaryQuery, [studentId]);
    const statsResult = await pool.query(statsQuery, [studentId]);

    const summary = {
      ...summaryResult.rows[0],
      ...statsResult.rows[0],
    };

    res.json(summary);
  } catch (err) {
    console.error('Get summary error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

module.exports = router;
