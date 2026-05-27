import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Message } from '../store';

interface Props {
  message: Message;
}

export function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex w-full mb-5 ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`flex max-w-[80%] gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
        {/* Avatar */}
        <div className="shrink-0 mt-1">
          {isUser ? (
            <div
              className="w-7 h-7 rounded-full flex items-center justify-center font-body text-xs font-semibold"
              style={{
                background: 'var(--color-user-bubble)',
                border: '1px solid var(--color-border-glow)',
                color: 'var(--color-lavender)',
              }}
            >
              U
            </div>
          ) : (
            <div
              className="w-7 h-7 rounded-full flex items-center justify-center text-sm"
              style={{
                background: 'rgba(201,168,76,0.1)',
                border: '1px solid rgba(201,168,76,0.25)',
                color: 'var(--color-gold)',
                boxShadow: '0 0 10px rgba(201,168,76,0.1)',
              }}
            >
              ✦
            </div>
          )}
        </div>

        {/* Bubble */}
        <div
          className="p-4 font-body text-[15px] leading-relaxed break-words"
          style={
            isUser
              ? {
                  background: 'var(--color-user-bubble)',
                  border: '1px solid var(--color-border-glow)',
                  borderRadius: '20px 20px 4px 20px',
                  color: 'var(--color-text-primary)',
                  overflowWrap: 'anywhere'
                }
              : {
                  background: 'var(--color-ai-bubble)',
                  borderLeft: '2px solid var(--color-lavender-dim)',
                  borderRadius: '20px 20px 20px 4px',
                  color: 'var(--color-text-primary)',
                  overflowWrap: 'anywhere'
                }
          }
        >
          {isUser ? (
            <span className="whitespace-pre-wrap">{message.content}</span>
          ) : (
            <div className="prose-astro">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>
          )}
        </div>
      </div>

      {/* Timestamp */}
      {message.timestamp && (
        <div className="self-end ml-2 mr-2">
          <span
            className="font-body text-[10px]"
            style={{ color: 'var(--color-text-muted)' }}
          >
            {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        </div>
      )}
    </div>
  );
}
