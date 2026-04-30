# Michael AI

Local voice AI that activates when you say **hey michael**.

It listens to the microphone, sends your message to a local AI model, speaks the response, and animates a PNG avatar while talking.

## Requirements

Python 3.9+

Install required libraries:

```
pip install pygame requests sounddevice soundfile numpy vosk
```

## Ollama

Install Ollama:

https://ollama.com/download

Pull the model used by this project:

```
ollama pull gemma3:4b
```

Start Ollama if it is not already running:

```
ollama serve
```

## Vosk Speech Model

Download:

https://alphacephei.com/vosk/models

Required model:

```
vosk-model-small-en-us-0.15
```

Extract the folder into the project directory.

## Run

```
python main.py
```

Say:

```
hey michael
```

Example:

```
hey michael what are you doing
```

## Notes

Mac uses `afplay` for audio playback.

If using Linux replace it with:

```
aplay
```

## Wake Word

The AI only activates when it hears:

```
hey michael
```
