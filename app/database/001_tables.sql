CREATE TABLE users (
	id SERIAL PRIMARY KEY,
	name VARCHAR(20) NOT NULL,
	last_name VARCHAR(20) NOT NULL,
	email VARCHAR(50) NOT NULL,
	password TEXT,
	new_password BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE status (
	id SERIAL PRIMARY KEY,
	status VARCHAR(20) NOT NULL
);
-- INSERT INTO  status (status)
-- VALUES ('new'), ('contacted'), ('interview'), ('offer'), ('discard')

CREATE TABLE job_vacancy (
	id SERIAL PRIMARY KEY,
	title VARCHAR(50) NOT NULL,
	area VARCHAR(50) NOT NULL,
	work_arrangement VARCHAR(50) NOT NULL,
	location VARCHAR(100) NOT NULL,
	minimum_experience VARCHAR(30) NOT NULL,
	education_level VARCHAR(30) NOT NULL,
	required_skills TEXT NOT NULL,
	lenguages VARCHAR(100) NOT NULL,
	description TEXT NOT NULL
)

CREATE TABLE candidates (
	id SERIAL PRIMARY KEY,
	name VARCHAR(50) NOT NULL, 
	last_name VARCHAR(50) NOT NULL,
	status VARCHAR(20) NOT NULL, 
	role VARCHAR(50) NOT NULL, 
	time_experience VARCHAR(30) NOT NULL, 
	compability INTEGER NOT NULL, 
	job_vacancy_id INTEGER NOT NULL, 
	saved BOOLEAN NOT NULL DEFAULT FALSE, 
	experience JSONB NOT NULL,
	technical_skills TEXT[] NOT NULL, 
	certifications TEXT[] NOT NULL, 
	languages TEXT[] NOT NULL, 
	specific_knowledges TEXT[] NOT NULL, 
	location VARCHAR(100) NOT NULL, 
	user_id INTEGER NOT NULL,
	updated_at DATE NOT NULL DEFAULT CURRENT_DATE,
	FOREIGN KEY (user_id) REFERENCES users(id),
	FOREIGN KEY (job_vacancy_id) REFERENCES job_vacancy(id)
);