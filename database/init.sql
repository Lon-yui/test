-- Initialize Thinka Clone Database

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- ENUM TYPES
-- ============================================================================

CREATE TYPE user_type AS ENUM ('student', 'teacher', 'parent', 'admin');
CREATE TYPE question_type AS ENUM ('multiple_choice', 'short_answer', 'essay');
CREATE TYPE question_difficulty AS ENUM ('easy', 'medium', 'hard', 'expert');
CREATE TYPE difficulty_level AS ENUM ('beginner', 'intermediate', 'advanced', 'expert');

-- ============================================================================
-- USERS & AUTHENTICATION
-- ============================================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    user_type user_type NOT NULL,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL,
    profile_picture_url VARCHAR(500),
    bio TEXT,
    is_active BOOLEAN DEFAULT true,
    email_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_user_type ON users(user_type);

-- ============================================================================
-- SUBJECTS & TOPICS (Curriculum Structure)
-- ============================================================================

CREATE TABLE subjects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    icon_url VARCHAR(500),
    display_order INT DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE topics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    subject_id UUID NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    difficulty_level difficulty_level NOT NULL DEFAULT 'beginner',
    grade_level VARCHAR(50),
    display_order INT DEFAULT 0,
    prerequisite_topic_ids UUID[] DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(subject_id, name)
);

CREATE INDEX idx_topics_subject_id ON topics(subject_id);
CREATE INDEX idx_topics_difficulty_level ON topics(difficulty_level);

-- ============================================================================
-- QUESTIONS
-- ============================================================================

CREATE TABLE questions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    topic_id UUID NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    question_type question_type NOT NULL,
    difficulty difficulty_level NOT NULL,
    explanation TEXT,
    marks INT DEFAULT 1,
    ai_generated BOOLEAN DEFAULT false,
    created_by_id UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_questions_topic_id ON questions(topic_id);
CREATE INDEX idx_questions_difficulty ON questions(difficulty);
CREATE INDEX idx_questions_created_by_id ON questions(created_by_id);

-- ============================================================================
-- QUESTION OPTIONS (For multiple choice questions)
-- ============================================================================

CREATE TABLE question_options (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    option_text TEXT NOT NULL,
    option_order INT NOT NULL,
    is_correct BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_question_options_question_id ON question_options(question_id);

-- ============================================================================
-- STUDENT PROGRESS & MASTERY
-- ============================================================================

CREATE TABLE student_topic_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topic_id UUID NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    questions_attempted INT DEFAULT 0,
    questions_correct INT DEFAULT 0,
    mastery_level DECIMAL(5,2) DEFAULT 0.00, -- 0-100 scale
    last_attempted_at TIMESTAMP,
    first_attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, topic_id)
);

CREATE INDEX idx_student_topic_progress_student_id ON student_topic_progress(student_id);
CREATE INDEX idx_student_topic_progress_topic_id ON student_topic_progress(topic_id);
CREATE INDEX idx_student_topic_progress_mastery_level ON student_topic_progress(mastery_level);

-- ============================================================================
-- QUESTION SUBMISSIONS & ANSWERS
-- ============================================================================

CREATE TABLE question_submissions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    submitted_answer TEXT,
    is_correct BOOLEAN,
    time_taken_seconds INT,
    score DECIMAL(5,2) DEFAULT 0, -- Can be partial credit
    max_score DECIMAL(5,2) DEFAULT 1.00,
    feedback TEXT,
    marked_by_ai BOOLEAN DEFAULT true,
    marked_at TIMESTAMP,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_question_submissions_student_id ON question_submissions(student_id);
CREATE INDEX idx_question_submissions_question_id ON question_submissions(question_id);
CREATE INDEX idx_question_submissions_submitted_at ON question_submissions(submitted_at);

-- ============================================================================
-- CLASSES (For Teacher Organization)
-- ============================================================================

CREATE TABLE classes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    teacher_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    class_code VARCHAR(20) UNIQUE,
    grade_level VARCHAR(50),
    max_students INT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_classes_teacher_id ON classes(teacher_id);

CREATE TABLE class_enrollments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    class_id UUID NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    enrollment_status VARCHAR(50) DEFAULT 'active', -- active, dropped, invited
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(class_id, student_id)
);

CREATE INDEX idx_class_enrollments_class_id ON class_enrollments(class_id);
CREATE INDEX idx_class_enrollments_student_id ON class_enrollments(student_id);

-- ============================================================================
-- ASSIGNMENTS
-- ============================================================================

CREATE TABLE assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    teacher_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    subject_id UUID REFERENCES subjects(id),
    topic_ids UUID[] DEFAULT '{}',
    number_of_questions INT NOT NULL DEFAULT 10,
    difficulty difficulty_level NOT NULL DEFAULT 'intermediate',
    time_limit_minutes INT,
    due_date TIMESTAMP,
    instructions TEXT,
    is_published BOOLEAN DEFAULT true,
    shuffle_questions BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_assignments_teacher_id ON assignments(teacher_id);
CREATE INDEX idx_assignments_due_date ON assignments(due_date);

CREATE TABLE assignment_classes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    assignment_id UUID NOT NULL REFERENCES assignments(id) ON DELETE CASCADE,
    class_id UUID NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(assignment_id, class_id)
);

CREATE INDEX idx_assignment_classes_assignment_id ON assignment_classes(assignment_id);

-- ============================================================================
-- ASSIGNMENT SUBMISSIONS
-- ============================================================================

CREATE TABLE assignment_submissions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    assignment_id UUID NOT NULL REFERENCES assignments(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    submitted_at TIMESTAMP,
    total_score DECIMAL(5,2) DEFAULT 0,
    max_score DECIMAL(5,2),
    percentage_score DECIMAL(5,2),
    status VARCHAR(50) DEFAULT 'in_progress', -- in_progress, submitted, graded
    time_spent_seconds INT,
    feedback TEXT,
    UNIQUE(assignment_id, student_id)
);

CREATE INDEX idx_assignment_submissions_assignment_id ON assignment_submissions(assignment_id);
CREATE INDEX idx_assignment_submissions_student_id ON assignment_submissions(student_id);

-- ============================================================================
-- LEARNING ANALYTICS
-- ============================================================================

CREATE TABLE student_daily_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    questions_attempted INT DEFAULT 0,
    questions_correct INT DEFAULT 0,
    time_spent_minutes INT DEFAULT 0,
    topics_studied UUID[] DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, date)
);

CREATE INDEX idx_student_daily_stats_student_id ON student_daily_stats(student_id);
CREATE INDEX idx_student_daily_stats_date ON student_daily_stats(date);

-- ============================================================================
-- REFRESH TOKENS (For JWT Session Management)
-- ============================================================================

CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    revoked_at TIMESTAMP
);

CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires_at ON refresh_tokens(expires_at);

-- ============================================================================
-- AUDIT LOGS
-- ============================================================================

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(255) NOT NULL,
    resource_type VARCHAR(255),
    resource_id UUID,
    details JSONB,
    ip_address VARCHAR(50),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

-- ============================================================================
-- STORED PROCEDURE: Update Student Topic Progress
-- ============================================================================

CREATE OR REPLACE FUNCTION update_student_topic_progress()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE student_topic_progress
    SET 
        questions_attempted = questions_attempted + 1,
        questions_correct = CASE WHEN NEW.is_correct THEN questions_correct + 1 ELSE questions_correct END,
        mastery_level = ROUND(
            (CAST(CASE WHEN NEW.is_correct THEN 1 ELSE 0 END + questions_correct AS DECIMAL) / 
             CAST(questions_attempted + 1 AS DECIMAL)) * 100, 2
        ),
        last_attempted_at = NEW.submitted_at,
        updated_at = CURRENT_TIMESTAMP
    WHERE student_id = NEW.student_id 
        AND topic_id = (SELECT topic_id FROM questions WHERE id = NEW.question_id);
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_student_topic_progress
AFTER INSERT ON question_submissions
FOR EACH ROW
EXECUTE FUNCTION update_student_topic_progress();

-- ============================================================================
-- SAMPLE DATA (Optional - for development)
-- ============================================================================

-- Insert sample subjects
INSERT INTO subjects (name, description, display_order) VALUES
    ('Mathematics', 'Core mathematics including algebra, geometry, and calculus', 1),
    ('English', 'English language and literature studies', 2),
    ('Science', 'Physics, Chemistry, and Biology combined', 3),
    ('Chinese', 'Chinese language and literature', 4),
    ('Physics', 'Physics including mechanics and electromagnetism', 5),
    ('Chemistry', 'Chemistry including organic and inorganic', 6),
    ('Biology', 'Biology including genetics and ecology', 7)
ON CONFLICT DO NOTHING;

-- Insert sample topics for Mathematics
INSERT INTO topics (subject_id, name, description, difficulty_level, grade_level) VALUES
    ((SELECT id FROM subjects WHERE name = 'Mathematics'), 'Algebra Basics', 'Introduction to algebraic expressions and equations', 'beginner', '7-8'),
    ((SELECT id FROM subjects WHERE name = 'Mathematics'), 'Quadratic Equations', 'Solving and analyzing quadratic equations', 'intermediate', '9-10'),
    ((SELECT id FROM subjects WHERE name = 'Mathematics'), 'Trigonometry', 'Trigonometric functions and identities', 'intermediate', '10-11'),
    ((SELECT id FROM subjects WHERE name = 'Mathematics'), 'Calculus Basics', 'Introduction to derivatives and integrals', 'advanced', '11-12')
ON CONFLICT DO NOTHING;

-- Create indexes for performance
CREATE INDEX idx_questions_topic_id_created_at ON questions(topic_id, created_at DESC);
CREATE INDEX idx_question_submissions_student_question ON question_submissions(student_id, question_id);
