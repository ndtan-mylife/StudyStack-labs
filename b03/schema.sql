DROP SCHEMA IF EXISTS b03 CASCADE;
CREATE SCHEMA b03;
SET search_path = b03;
CREATE TABLE accounts (id int PRIMARY KEY, owner int NOT NULL, balance bigint NOT NULL CHECK (balance >= 0));
CREATE TABLE ledger (user_id int, key text, account int REFERENCES accounts, amount bigint NOT NULL);
CREATE TABLE requests (user_id int, key text, asked text, result text, UNIQUE (user_id, key));
