SELECT 'CREATE DATABASE db_airline' 
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'db_airline')\gexec
\c db_airline
CREATE TABLE IF NOT EXISTS trip (
    id SERIAL NOT NULL,
    company VARCHAR NOT NULL,
    plane VARCHAR NOT NULL,
    town_form VARCHAR NOT NULL,
    town_to VARCHAR NOT NULL,
    time_out TIMESTAMP NOT NULL,
    time_in TIMESTAMP NOT NULL,
    CONSTRAINT "PK_trip" PRIMARY KEY ("id")
);
CREATE TABLE IF NOT EXISTS pass_in_trip (
    id SERIAL NOT NULL,
    trip INT NOT NULL,
    passenger INT NOT NULL,
    place VARCHAR NOT NULL,
    CONSTRAINT "PK_pass_in_trip" PRIMARY KEY ("id")
);
CREATE TABLE IF NOT EXISTS passenger (
    id SERIAL NOT NULL,
    name VARCHAR NOT NULL,
    CONSTRAINT "PK_passenger" PRIMARY KEY ("id")
);
CREATE TABLE IF NOT EXISTS company (
    id SERIAL NOT NULL,
    name VARCHAR NOT NULL,
    CONSTRAINT "PK_company" PRIMARY KEY ("id")
);