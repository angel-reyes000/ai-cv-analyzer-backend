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