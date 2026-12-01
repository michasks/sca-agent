-- 1. Создаем пользователей (роли)
-- WITH LOGIN позволяет им подключаться к БД
-- PASSWORD задает пароль
CREATE USER sca_agent_app WITH LOGIN PASSWORD 'kHxhJxoxdH4oUDuClcVuR81ZZ8XH';

-- 2. Создаем базы данных
-- OWNER назначает владельца, но нам нужно дать права обоим, поэтому пока ставим текущего суперпользователя (postgres)
CREATE DATABASE sca_agent OWNER postgres;

-- 3. Выдаем полные права
-- В PostgreSQL "полные права" обычно означают роль "createdb" (создание бд) и членство в роли текущего владельца
-- Чтобы пользователи могли делать в базах всё, добавим их в роль владельца базы или сделаем владельцами.

\connect sca_agent
CREATE SCHEMA main AUTHORIZATION sca_agent_app;