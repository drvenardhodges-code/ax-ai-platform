# AX — AI Platform

A modern, responsive AI workspace for chat, research, writing, coding and creative tools.

## Stack
- Next.js 15 + React 19 + TypeScript
- Tailwind CSS
- Lucide icons
- Planned: Supabase authentication and storage; pluggable AI inference providers

## Local development
```bash
npm install
npm run dev
```

Open http://localhost:3000.

## Current status
The first UI foundation is in place. The interface is a frontend prototype; live AI responses, authentication, file processing, voice and image generation are not connected yet.

## Security
Never commit API keys. Add provider credentials as server-side environment variables in your deployment environment.