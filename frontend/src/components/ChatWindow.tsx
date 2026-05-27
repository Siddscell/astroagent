import { useEffect, useRef, useState } from 'react';
import { useAppStore } from '../store';
import { useChat } from '../hooks/useChat';
import { ChatSidebar } from './ChatSidebar';
import { MessageBubble } from './MessageBubble';
import { ToolActivityStrip } from './ToolActivityStrip';
import { StreamingMessage } from './StreamingMessage';
import { InputArea } from './InputArea';

export function ChatWindow() {
  const messages = useAppStore((s) => s.messages);
  const isStreaming = useAppStore((s) => s.isStreaming);
  const currentStreamText = useAppStore((s) => s.currentStreamText);
  const toolStatus = useAppStore((s) => s.toolStatus);
  const error = useAppStore((s) => s.error);
  const { sendMessage } = useChat();
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentStreamText, toolStatus]);

  const handleSend = () => {
    if (!input.trim() || isStreaming) return;
    const text = input;
    setInput('');
    sendMessage(text);
  };

  const handleRetry = () => {
    const lastUserMessage = messages.filter(m => m.role === 'user').pop();
    if (lastUserMessage) {
      sendMessage(lastUserMessage.content);
    }
  };

  return (
    <div className="flex h-[100dvh] overflow-hidden">
      {/* Sidebar */}
      <ChatSidebar />

      {/* Main chat area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header
          className="shrink-0 px-6 py-3 border-b flex items-center gap-2"
          style={{
            borderColor: 'var(--color-border)',
            background: 'rgba(10,6,24,0.8)',
            backdropFilter: 'blur(12px)',
          }}
        >
          <span style={{ color: 'var(--color-gold)' }} className="text-lg">✦</span>
          <div>
            <h1
              className="font-heading text-xl font-light tracking-wide"
              style={{ color: 'var(--color-text-primary)' }}
            >
              Aradhana
            </h1>
          </div>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-6 py-6">
          {messages.length === 0 && !isStreaming && (
            <div className="flex items-center justify-center h-full">
              <p
                className="font-body text-sm text-center"
                style={{ color: 'var(--color-text-muted)' }}
              >
                Your chart is being cast…
              </p>
            </div>
          )}

          <div className="max-w-3xl mx-auto space-y-1">
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}

            {isStreaming && (
              <>
                <ToolActivityStrip status={toolStatus} isStreaming={isStreaming} />
                <StreamingMessage text={currentStreamText} />
              </>
            )}
            
            {error && (
              <div className="flex w-full justify-start my-4 ml-12">
                <div 
                  className="flex flex-col gap-3 px-5 py-4 rounded-xl max-w-[80%]"
                  style={{
                    background: 'rgba(50,15,20,0.4)',
                    border: '1px solid rgba(220,50,50,0.3)',
                  }}
                >
                  <p className="font-body text-sm text-red-200">{error}</p>
                  <button 
                    onClick={handleRetry}
                    className="self-start px-4 py-1.5 rounded-full font-body text-xs font-medium transition-colors"
                    style={{
                      background: 'var(--color-gold)',
                      color: 'var(--color-void)',
                    }}
                  >
                    Try Again
                  </button>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} className="h-2" />
          </div>
        </div>

        {/* Input */}
        <InputArea
          value={input}
          onChange={setInput}
          onSend={handleSend}
          disabled={isStreaming}
        />
      </div>
    </div>
  );
}
