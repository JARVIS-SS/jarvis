import './voice-controls.css';
import { useEffect, useRef, useState } from 'react';

type SpeechRecognitionResultLike = { isFinal: boolean; 0: { transcript: string } };
type SpeechRecognitionEventLike = { resultIndex: number; results: ArrayLike<SpeechRecognitionResultLike> };
type SpeechRecognitionLike = {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
};
type SpeechWindow = Window & {
  SpeechRecognition?: new () => SpeechRecognitionLike;
  webkitSpeechRecognition?: new () => SpeechRecognitionLike;
};

function removeWakePhrase(text: string): string {
  return text
    .replace(/(?:^|\\s|[,،.!؟])(?:(?:يا|hey)\\s*)?(?:جارفيس|جارفس|jarvis)(?=$|\\s|[,،.!؟])/giu, ' ')
    .replace(/\\s+/g, ' ')
    .trim();
}

type VoiceControlsProps = {
  onTranscript: (transcript: string) => void;
  textToSpeak: string;
};

export default function VoiceControls({ onTranscript, textToSpeak }: VoiceControlsProps) {
  const [recording, setRecording] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [language, setLanguage] = useState<'ar-EG' | 'en-US'>('ar-EG');
  const [message, setMessage] = useState('');
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);

  useEffect(() => () => {
    recognitionRef.current?.stop();
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  }, []);

  function toggleRecording() {
    const speechWindow = window as SpeechWindow;
    const Recognition = speechWindow.SpeechRecognition || speechWindow.webkitSpeechRecognition;
    if (!Recognition) {
      setMessage('التعرّف على الصوت غير مدعوم في هذا المتصفح. جرّب Chrome أو Edge أو اكتب رسالتك.');
      return;
    }
    if (recording) {
      recognitionRef.current?.stop();
      setRecording(false);
      return;
    }

    const recognition = new Recognition();
    recognition.lang = language;
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.onresult = (event) => {
      const transcript = Array.from({ length: event.results.length }, (_, index) => event.results[index])
        .filter((result) => result?.isFinal)
        .map((result) => result[0].transcript)
        .join(' ')
        .trim();
      if (transcript) {
        const command = removeWakePhrase(transcript);
        if (command) {
          onTranscript(command);
          setMessage(command === transcript ? 'تم تحويل كلامك إلى نص. راجعه ثم أرسله.' : 'تم التقاط نداء جارفيس واستخراج طلبك. راجعه ثم أرسله.');
        } else {
          setMessage('سمعت نداء جارفيس، لكن لم ألتقط طلبًا بعد. اضغط الميكروفون وقل طلبك.');
        }
      }
    };
    recognition.onerror = (event) => {
      setMessage(event.error === 'not-allowed' ? 'اسمح للمتصفح باستخدام الميكروفون لتفعيل الإدخال الصوتي.' : 'تعذر التعرّف على الصوت. حاول مرة أخرى أو اكتب رسالتك.');
      setRecording(false);
    };
    recognition.onend = () => setRecording(false);
    recognitionRef.current = recognition;
    setMessage('');
    setRecording(true);
    try {
      recognition.start();
    } catch {
      setRecording(false);
      setMessage('تعذر بدء الميكروفون. تحقق من صلاحيات المتصفح.');
    }
  }

  function toggleSpeech() {
    if (!('speechSynthesis' in window)) {
      setMessage('قراءة الرد صوتيًا غير مدعومة في هذا المتصفح.');
      return;
    }
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    if (!textToSpeak.trim()) {
      setMessage('أرسل رسالة أولًا ليقرأ جارفيس رده.');
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.lang = language;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => {
      setSpeaking(false);
      setMessage('تعذرت قراءة الرد. جرّب متصفحًا آخر.');
    };
    setMessage('');
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }

  return (
    <div className="voice-controls" aria-label="التحكم الصوتي">
      <div className="voice-toolbar">
        <label className="voice-language">
          <span>لغة الصوت</span>
          <select
            value={language}
            disabled={recording || speaking}
            onChange={(event) => setLanguage(event.target.value as 'ar-EG' | 'en-US')}
            aria-label="اختيار لغة الصوت"
          >
            <option value="ar-EG">العربية</option>
            <option value="en-US">English</option>
          </select>
        </label>
        <div className="voice-buttons">
          <button className={`voice-button ${recording ? 'is-recording' : ''}`} type="button" onClick={toggleRecording} aria-pressed={recording}>
            <span aria-hidden="true">{recording ? '■' : '🎙'}</span> {recording ? 'إيقاف التسجيل' : 'تحدث إلى جارفيس'}
          </button>
          <button className="voice-button" type="button" onClick={toggleSpeech} aria-pressed={speaking} disabled={!textToSpeak.trim()}>
            <span aria-hidden="true">{speaking ? '■' : '🔊'}</span> {speaking ? 'إيقاف القراءة' : 'استمع للرد'}
          </button>
        </div>
      </div>
      {recording && <p className="voice-status" role="status">جارٍ الاستماع… تكلّم الآن.</p>}
      {message && <p className="voice-status" role="status">{message}</p>}
      <p className="voice-hint">اختر العربية أو الإنجليزية قبل التحدث. دعم التعرّف على الصوت والأصوات المتاحة يعتمد على المتصفح والجهاز.</p>
    </div>
  );
}
