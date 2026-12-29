-- AX conversation storage
-- Run this in Supabase SQL Editor for project wzyecfguapmwcvwidlwn.

create table if not exists public.ax_conversations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null default 'New conversation',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.ax_messages (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references public.ax_conversations(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('user', 'assistant', 'system')),
  content text not null check (char_length(content) between 1 and 50000),
  created_at timestamptz not null default now()
);

create index if not exists ax_conversations_user_updated_idx
  on public.ax_conversations (user_id, updated_at desc);

create index if not exists ax_messages_conversation_created_idx
  on public.ax_messages (conversation_id, created_at asc);

alter table public.ax_conversations enable row level security;
alter table public.ax_messages enable row level security;

drop policy if exists "Users can read their AX conversations" on public.ax_conversations;
create policy "Users can read their AX conversations"
  on public.ax_conversations for select
  to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Users can create their AX conversations" on public.ax_conversations;
create policy "Users can create their AX conversations"
  on public.ax_conversations for insert
  to authenticated
  with check (auth.uid() = user_id);

drop policy if exists "Users can update their AX conversations" on public.ax_conversations;
create policy "Users can update their AX conversations"
  on public.ax_conversations for update
  to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

drop policy if exists "Users can delete their AX conversations" on public.ax_conversations;
create policy "Users can delete their AX conversations"
  on public.ax_conversations for delete
  to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Users can read their AX messages" on public.ax_messages;
create policy "Users can read their AX messages"
  on public.ax_messages for select
  to authenticated
  using (
    auth.uid() = user_id
    and exists (
      select 1 from public.ax_conversations c
      where c.id = conversation_id and c.user_id = auth.uid()
    )
  );

drop policy if exists "Users can create their AX messages" on public.ax_messages;
create policy "Users can create their AX messages"
  on public.ax_messages for insert
  to authenticated
  with check (
    auth.uid() = user_id
    and exists (
      select 1 from public.ax_conversations c
      where c.id = conversation_id and c.user_id = auth.uid()
    )
  );

drop policy if exists "Users can delete their AX messages" on public.ax_messages;
create policy "Users can delete their AX messages"
  on public.ax_messages for delete
  to authenticated
  using (
    auth.uid() = user_id
    and exists (
      select 1 from public.ax_conversations c
      where c.id = conversation_id and c.user_id = auth.uid()
    )
  );

grant select, insert, update, delete on public.ax_conversations to authenticated;
grant select, insert, delete on public.ax_messages to authenticated;
