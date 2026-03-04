# Whisper.cpp Voice Integration for OpenClaw

Голосовая транскрибация для Telegram бота OpenClaw.

## Установка

```bash
# Клонировать и собрать
cd /data/.openclaw/workspace
git clone https://github.com/ggerganov/whisper.cpp.git
cd whisper.cpp
make -j$(nproc)

# Скачать модели
bash models/download-ggml-model.sh base
bash models/download-ggml-model.sh small

# Установить ffmpeg
brew install ffmpeg
```

## Использование

### Ручная транскрибация
```bash
./scripts/voice-bridge.sh transcribe <audio_file>
```

### Через Python скрипт
```bash
python3 scripts/voice_handler.py <file_id_or_path>
```

### В Telegram
Просто отправь голосовое сообщение боту — оно будет автоматически транскрибировано.

## Модели
- `base` — быстрая, 74M параметров
- `small` — лучшее качество, 466M параметров (рекомендуется для русского)

## Интеграция с OpenClaw
Добавь в `openclaw.json`:
```json
{
  "voice": {
    "enabled": true,
    "transcription": {
      "provider": "whisper.cpp",
      "model": "small",
      "language": "ru"
    }
  }
}
```

## Репозиторий
https://github.com/jack-kholmogorov-bot/whisper-voice
