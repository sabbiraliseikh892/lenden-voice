import { useState, useRef, type FormEvent, type KeyboardEvent } from "react";
import { Send, Mic, MicOff } from "lucide-react";
import toast from "react-hot-toast";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

const LANGUAGES = [
  { label: "English", value: "en-IN" },
  { label: "বাংলা", value: "bn-IN" },
  { label: "हिन्दी", value: "hi-IN" },
];

interface SpeechRecognitionResult {
  readonly isFinal: boolean;
  readonly [index: number]: {
    readonly transcript: string;
  };
}

interface SpeechRecognitionEvent extends Event {
  readonly resultIndex: number;
  readonly results: ArrayLike<SpeechRecognitionResult>;
}

interface SpeechRecognitionErrorEvent extends Event {
  readonly error: string;
}

interface SpeechRecognitionInstance {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: SpeechRecognitionEvent) => void) | null;
  onerror: ((event: SpeechRecognitionErrorEvent) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type SpeechRecognitionConstructor = new () => SpeechRecognitionInstance;

function ChatInput({ onSend, disabled = false }: ChatInputProps) {
  const [message, setMessage] = useState("");
  const [language, setLanguage] = useState("en-IN");
  const [isListening, setIsListening] = useState(false);

  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null);

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const trimmedMessage = message.trim();

    if (!trimmedMessage || disabled) return;

    if (isListening) {
      recognitionRef.current?.stop();
    }

    onSend(trimmedMessage);
    setMessage("");
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  };

  const handleVoiceInput = () => {
    const browserWindow = window as typeof window & {
      SpeechRecognition?: SpeechRecognitionConstructor;
      webkitSpeechRecognition?: SpeechRecognitionConstructor;
    };

    const SpeechRecognitionAPI =
      browserWindow.SpeechRecognition || browserWindow.webkitSpeechRecognition;

    if (!SpeechRecognitionAPI) {
      toast.error("Speech recognition is not supported by this browser.");
      return;
    }

    if (isListening) {
      recognitionRef.current?.stop();
      return;
    }

    const recognition = new SpeechRecognitionAPI();

    recognition.lang = language;
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onresult = (event) => {
      let transcript = "";

      for (let i = 0; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript;
      }

      setMessage(transcript);
    };

    recognition.onerror = (event) => {
      setIsListening(false);
      recognitionRef.current = null;

      if (event.error === "not-allowed") {
        toast.error("Please allow microphone access in your browser.");
      } else if (event.error !== "no-speech" && event.error !== "aborted") {
        toast.error(`Voice recognition failed: ${event.error}`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      recognitionRef.current = null;
    };

    try {
      recognitionRef.current = recognition;
      recognition.start();
      setIsListening(true);
    } catch {
      recognitionRef.current = null;
      setIsListening(false);
      toast.error("Unable to start voice recognition.");
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="border-t border-slate-200 bg-white p-4"
    >
      <div className="mb-3 flex items-center justify-between">
        <label
          htmlFor="voice-language"
          className="text-xs font-medium text-slate-600"
        >
          Voice language
        </label>

        <select
          id="voice-language"
          value={language}
          onChange={(event) => setLanguage(event.target.value)}
          disabled={disabled || isListening}
          className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700 outline-none focus:border-blue-500"
        >
          {LANGUAGES.map((item) => (
            <option key={item.value} value={item.value}>
              {item.label}
            </option>
          ))}
        </select>
      </div>

      <div className="flex items-end gap-3 rounded-2xl border border-slate-300 bg-slate-50 p-2 focus-within:border-blue-500">
        <textarea
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about inventory, sales, or business operations..."
          rows={1}
          disabled={disabled}
          className="max-h-32 min-h-10 flex-1 resize-none bg-transparent px-3 py-2 text-sm text-slate-800 outline-none placeholder:text-slate-400 disabled:cursor-not-allowed"
        />

        <button
          type="button"
          onClick={handleVoiceInput}
          disabled={disabled}
          className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-white transition ${
            isListening
              ? "animate-pulse bg-red-600 hover:bg-red-700"
              : "bg-slate-600 hover:bg-slate-700"
          } disabled:cursor-not-allowed disabled:bg-slate-300`}
          aria-label={isListening ? "Stop voice input" : "Start voice input"}
          title={isListening ? "Stop recording" : "Start voice input"}
        >
          {isListening ? <MicOff size={18} /> : <Mic size={18} />}
        </button>

        <button
          type="submit"
          disabled={!message.trim() || disabled}
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300"
          aria-label="Send message"
        >
          <Send size={18} />
        </button>
      </div>

      <p className="mt-2 text-center text-xs text-slate-400">
        {isListening
          ? "Listening... Speak now. Click the microphone to stop."
          : "Press Enter to send · Shift + Enter for a new line"}
      </p>
    </form>
  );
}

export default ChatInput;
