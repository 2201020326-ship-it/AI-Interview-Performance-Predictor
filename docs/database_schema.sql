-- PostgreSQL / MySQL compatible schema

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE interview_reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    github_username VARCHAR(100),
    job_description TEXT,

    technical_score DECIMAL(5,2) NOT NULL,
    communication_score DECIMAL(5,2) NOT NULL,
    selection_probability DECIMAL(5,2) NOT NULL,

    resume_features JSON NOT NULL,
    answer_features JSON NOT NULL,
    github_features JSON NOT NULL,
    improvement_suggestions JSON NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_reports_user_id ON interview_reports(user_id);
