import { useCallback, useEffect, useState } from "react";
import type { ChatMessage } from "../../types/conversation";
import ReactMarkdown from "react-markdown";
import { Volume2, VolumeX } from "lucide-react";
import toast from "react-hot-toast";

interface MessageBubbleProps {
  message: ChatMessage;
}

// --------------------------------------------------
// REMOVE MARKDOWN FORMATTING
// --------------------------------------------------

const getPlainText = (text: string) => {
  return text
    .replace(/#{1,6}\s/g, "")
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/\*(.*?)\*/g, "$1")
    .replace(/`(.*?)`/g, "$1")
    .replace(/^\s*[-*]\s/gm, "")
    .replace(/^\s*\d+\.\s/gm, "")
    .replace(/\[(.*?)\]\(.*?\)/g, "$1")
    .trim();
};

// --------------------------------------------------
// SELECT VOICE BASED ON LANGUAGE
// --------------------------------------------------

const getPreferredVoice = (
  voices: SpeechSynthesisVoice[],
  language: string,
): SpeechSynthesisVoice | null => {
  const normalizedLanguage = language.toLowerCase();

  // English (India) - Microsoft Neerja
  if (normalizedLanguage.startsWith("en")) {
    return (
      voices.find(
        (voice) =>
          voice.name.toLowerCase().includes("neerja") &&
          voice.lang.toLowerCase() === "en-in",
      ) ??
      voices.find((voice) => voice.lang.toLowerCase() === "en-in") ??
      null
    );
  }

  // Bengali (India) - Microsoft Anima
  if (normalizedLanguage.startsWith("bn")) {
    return (
      voices.find(
        (voice) =>
          voice.name.toLowerCase().includes("anima") &&
          voice.lang.toLowerCase() === "bn-in",
      ) ??
      voices.find((voice) => voice.lang.toLowerCase() === "bn-in") ??
      null
    );
  }

  // Hindi (India)
  if (normalizedLanguage.startsWith("hi")) {
    return voices.find((voice) => voice.lang.toLowerCase() === "hi-in") ?? null;
  }

  return null;
};

// --------------------------------------------------
// DETECT MESSAGE LANGUAGE
// --------------------------------------------------

const detectLanguage = (text: string): string => {
  // Bengali Unicode range
  if (/[\u0980-\u09FF]/.test(text)) {
    return "bn-IN";
  }

  // Devanagari Unicode range (Hindi)
  if (/[\u0900-\u097F]/.test(text)) {
    return "hi-IN";
  }

  // Default: English (India)
  return "en-IN";
};

// --------------------------------------------------
// MESSAGE BUBBLE
// --------------------------------------------------

function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  const [isSpeaking, setIsSpeaking] = useState(false);

  // --------------------------------------------------
  // SPEAK COMPLETE RESPONSE USING ONE VOICE
  // --------------------------------------------------

  const speakMessage = useCallback((text: string) => {
    if (!("speechSynthesis" in window)) {
      toast.error("Text-to-Speech is not supported by this browser.");
      return () => {};
    }

    const plainText = getPlainText(text);

    if (!plainText) {
      return () => {};
    }

    const speech = window.speechSynthesis;

    // Stop previous speech.
    speech.cancel();

    let cancelled = false;

    // Detect language from message text.
    const detectedLanguage = detectLanguage(plainText);

    const startSpeaking = (voices: SpeechSynthesisVoice[]) => {
      if (cancelled) {
        return;
      }

      // Select preferred voice for detected language.
      const selectedVoice = getPreferredVoice(voices, detectedLanguage);

      const utterance = new SpeechSynthesisUtterance(plainText);

      utterance.voice = selectedVoice;

      // Use selected voice language.
      utterance.lang = selectedVoice?.lang ?? detectedLanguage;

      utterance.rate = 0.9;
      utterance.pitch = 1;
      utterance.volume = 1;

      utterance.onstart = () => {
        if (!cancelled) {
          setIsSpeaking(true);
        }
      };

      utterance.onend = () => {
        if (!cancelled) {
          setIsSpeaking(false);
        }
      };

      utterance.onerror = (event) => {
        if (cancelled) {
          return;
        }

        setIsSpeaking(false);

        if (event.error !== "canceled" && event.error !== "interrupted") {
          toast.error("Unable to play voice response.");
        }
      };

      // One utterance and one voice for the complete response.
      speech.speak(utterance);
    };

    // Browser voices may load asynchronously.
    const availableVoices = speech.getVoices();

    if (availableVoices.length > 0) {
      startSpeaking(availableVoices);
    } else {
      const handleVoicesChanged = () => {
        const voices = speech.getVoices();

        if (voices.length > 0) {
          speech.removeEventListener("voiceschanged", handleVoicesChanged);

          startSpeaking(voices);
        }
      };

      speech.addEventListener("voiceschanged", handleVoicesChanged);
    }

    // Cleanup function.
    return () => {
      cancelled = true;

      speech.cancel();
      setIsSpeaking(false);
    };
  }, []);

  // --------------------------------------------------
  // AUTOMATIC TEXT TO SPEECH
  // --------------------------------------------------

  useEffect(() => {
    if (message.role !== "assistant") {
      return;
    }

    const cleanup = speakMessage(message.content);

    return cleanup;
  }, [message.content, message.role, speakMessage]);

  // --------------------------------------------------
  // MANUAL SPEECH CONTROL
  // --------------------------------------------------

  const handleSpeak = () => {
    if (!("speechSynthesis" in window)) {
      toast.error("Text-to-Speech is not supported by this browser.");
      return;
    }

    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }

    speakMessage(message.content);
  };

  // --------------------------------------------------
  // RENDER MESSAGE
  // --------------------------------------------------

  return (
    <div className={`flex w-full ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 shadow-sm ${
          isUser
            ? "rounded-br-sm bg-blue-600 text-white"
            : "rounded-bl-sm border border-slate-200 bg-white text-slate-800"
        }`}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap break-words text-sm leading-6">
            {message.content}
          </p>
        ) : (
          <div className="prose prose-sm max-w-none break-words prose-ul:my-2 prose-ol:my-2 prose-li:my-1 prose-p:my-2 prose-strong:font-semibold">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        )}

        <div className="mt-2 flex items-center justify-between">
          {!isUser ? (
            <button
              type="button"
              onClick={handleSpeak}
              className={`flex h-7 w-7 items-center justify-center rounded-full transition ${
                isSpeaking
                  ? "bg-blue-100 text-blue-700"
                  : "text-slate-400 hover:bg-slate-100 hover:text-blue-600"
              }`}
              title={isSpeaking ? "Stop speaking" : "Listen to response"}
              aria-label={isSpeaking ? "Stop speaking" : "Listen to response"}
            >
              {isSpeaking ? <VolumeX size={16} /> : <Volume2 size={16} />}
            </button>
          ) : (
            <span />
          )}

          <p
            className={`text-xs ${isUser ? "text-blue-100" : "text-slate-400"}`}
          >
            {message.timestamp.toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </p>
        </div>
      </div>
    </div>
  );
}

export default MessageBubble;
