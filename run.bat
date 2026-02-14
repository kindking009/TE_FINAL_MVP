@echo off
echo 🚀 Запуск AI-HR Screener в Docker...
docker-compose up --build -d
echo ✅ Система запущена!
echo 🌐 Бэкенд доступен по адресу: http://localhost:8000
echo 📚 Документация: http://localhost:8000/docs
pause