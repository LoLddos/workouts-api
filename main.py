# === ПОВТОРЕНИЕ ВЧЕРАШНЕГО ДНЯ: Трекер тренировок (workouts_api.py) ===
# 1. База "workouts.db", таблица workouts:
#    id (автономер), title (TEXT), minutes (INTEGER).
# 2. Функции базы:
#    - init_workouts()             -> создаёт таблицу (вызвать при старте!)
#    - add_workout(title, minutes) -> вставляет запись в базу
#    - get_all_workouts()          -> возвращает все строки из базы
# 3. Схема NewWorkout(BaseModel): title (str), minutes (int).
# 4. 3 адреса FastAPI:
#    - POST /workouts                  -> добавляет тренировку в базу
#    - GET  /workouts                  -> возвращает все тренировки
#    - GET  /workouts/long/{min_minutes} -> принимает min_minutes (int),
#                                           берёт все тренировки через get_all_workouts()
#                                           и циклом for отбирает те, где minutes >= min_minutes
#                                           (возвращает чистый список без обёртки в словарь).
# Учти вчерашние замечания:
# - не используй слово all для имени переменной;
# - переменные называй по смыслу (workouts, workout).
# ПРОВЕРКА В БРАУЗЕРЕ:
# 1. Запусти: uvicorn workouts_api:app --reload
# 2. Через /docs -> POST /workouts добавь ("Бег", 45) и ("Зарядка", 15).
# 3. Проверь /workouts и /workouts/long/30 (должна вернуться только тренировка "Бег").

import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
app = FastAPI()
def init_workouts():
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS workouts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    minutes INTEGER
    )
''')
    conn.commit()
    conn.close()

def add_workouts(title, minutes):
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO workouts (title, minutes) VALUES (?, ?)', (title, minutes))
    conn.commit()
    conn.close()

def get_all_workouts():
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM workouts')
    rows = cursor.fetchall()
    conn.close()
    return rows


class NewWorkout(BaseModel):
    title: str
    minutes: int

@app.post('/workouts')
def new_workout(workout: NewWorkout):
    add_workouts(workout.title, workout.minutes)
    return {'status': 'added', 'name':workout.title}

@app.get('/workouts')
def all_workouts():
    return get_all_workouts()

@app.get('/workouts/long/{min_minutes}')
def get_long_workouts(min_minutes: int):
    workouts = get_all_workouts()
    result = []
    for workout in workouts:
        if workout[2] >= min_minutes:
            result.append(workout)
    return result

def delete_workout(workout_id):
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM workouts WHERE id = ?', (workout_id,))
    conn.commit()
    conn.close()

@app.delete('/workouts/{workout_id}')
def remove_workout(workout_id: int):
    delete_workout(workout_id)
    return {'deleted': workout_id}

def get_workout_by_id(workout_id):
    conn = sqlite3.connect('workouts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM workouts WHERE id = ?', (workout_id,))
    rows = cursor.fetchone()
    conn.close()
    return rows

@app.get('/workouts/{workout_id}')
def default_workout(workout_id: int):
    workout = get_workout_by_id(workout_id)
    if workout is None:
        raise HTTPException(status_code=404, detail='Тренировка не найдена')
    return workout

init_workouts()