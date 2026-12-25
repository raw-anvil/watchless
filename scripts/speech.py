"""Extract mono PCM and run the native Whisper backend."""

import platform
import subprocess
import sys


def transcribe(video, model, language, folder):
    wav = folder / "audio.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-i",
            str(video),
            "-vn",
            "-ar",
            "16000",
            "-ac",
            "1",
            str(wav),
        ],
        check=True,
    )
    if sys.platform == "darwin" and platform.machine() == "arm64":
        import mlx_whisper

        repo = "mlx-community/whisper-" + model + "-mlx"
        result = mlx_whisper.transcribe(
            str(wav),
            path_or_hf_repo=repo,
            language=language,
            verbose=None,
            condition_on_previous_text=False,
        )
        return result["language"], [
            {
                "start": round(s["start"], 2),
                "end": round(s["end"], 2),
                "text": s["text"].strip(),
            }
            for s in result["segments"]
            if s["text"].strip()
        ]
    from faster_whisper import WhisperModel

    engine = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = engine.transcribe(
        str(wav), language=language, condition_on_previous_text=False
    )
    return info.language, [
        {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
        for s in segments
        if s.text.strip()
    ]
