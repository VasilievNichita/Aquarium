# OceanPoints - Fish Aquarium Collector Game

## Problem Statement
Создать приложение с аквариумом и системой коллекционирования рыбок:
- Регистрация пользователей (JWT)
- 3D аквариум с плавающими рыбками
- Кейсы с анимацией барабана
- Таблица лидеров
- Система редкости и очков

## Architecture

### Backend (FastAPI + MongoDB)
- **Auth**: JWT-based registration/login
- **Fish Database**: 29 видов рыбок с 6 уровнями редкости
- **Case System**: Открытие кейсов с вероятностным выпадением
- **Leaderboard**: Таблица с очками и коллекциями

### Frontend (React + Tailwind)
- **AuthPage**: Вход/Регистрация
- **MainPage**: Аквариум + Кейсы + Лидеры
- **Components**: Aquarium, CaseOpener, FishInfoPanel, Leaderboard

## User Personas
- Коллекционеры рыбок
- Геймеры (gacha-механики)
- Casual пользователи

## Core Requirements
1. ✅ JWT аутентификация
2. ✅ 3D CSS аквариум с анимациями
3. ✅ Система редкости (6 уровней)
4. ✅ Кейсы с барабанной анимацией
5. ✅ Таблица лидеров (real-time)
6. ✅ Панель информации о рыбке
7. ✅ 29 уникальных рыбок
8. ✅ Тестовый endpoint для спинов

## What's Implemented (Feb 2026)

### Backend Endpoints
- POST /api/auth/register - Регистрация
- POST /api/auth/login - Вход
- GET /api/auth/me - Текущий пользователь
- GET /api/fish - Все рыбки
- GET /api/fish/{id} - Информация о рыбке
- GET /api/aquarium - Рыбки в аквариуме
- GET /api/case/status - Статус прокруток
- POST /api/case/open - Открыть кейс
- GET /api/case/reel - Барабан для анимации
- POST /api/case/add-spins - Добавить спины (тест)
- GET /api/leaderboard - Таблица лидеров
- GET /api/user/collection - Коллекция пользователя

### Rarity System
| Редкость | Шанс | Очки |
|----------|------|------|
| Common | 40% | 10 |
| Uncommon | 30% | 25 |
| Rare | 20% | 50 |
| Epic | 7% | 100 |
| Legendary | 2.5% | 250 |
| Mythical | 0.5% | 500 |

## Prioritized Backlog

### P0 (Выполнено)
- ✅ Регистрация/вход
- ✅ Аквариум
- ✅ Кейсы
- ✅ Лидерборд

### P1 (Рекомендуется)
- [ ] Ежедневные награды
- [ ] Звуковые эффекты
- [ ] Достижения

### P2 (Улучшения)
- [ ] Анимация плавания рыбок улучшенная
- [ ] Социальные функции (друзья)
- [ ] Торговля рыбками между игроками

## Next Tasks
1. Добавить звуковые эффекты при открытии кейса
2. Реализовать систему достижений
3. Добавить коллекцию пользователя на отдельную страницу
