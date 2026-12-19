create extension if not exists vector;
create table profiles(id uuid primary key, email text, display_name text, created_at timestamptz default now());
create table documents(id uuid primary key default gen_random_uuid(), owner_id uuid not null, title text, spoken_name text, storage_path text, pages int, status text default 'queued', created_at timestamptz default now());
create table chunks(id uuid primary key default gen_random_uuid(), document_id uuid references documents(id) on delete cascade, owner_id uuid not null, page int, line_start int, line_end int, text text, embedding vector(384));
create table chats(id uuid primary key default gen_random_uuid(), owner_id uuid not null, mode text, document_id uuid, created_at timestamptz default now());
create table messages(id uuid primary key default gen_random_uuid(), chat_id uuid references chats(id) on delete cascade, role text, text text, citations_json jsonb, created_at timestamptz default now());
create table api_keys(id uuid primary key default gen_random_uuid(), owner_id uuid not null, provider text, key_encrypted text, created_at timestamptz default now(), unique(owner_id,provider));
create table jobs(id uuid primary key default gen_random_uuid(), owner_id uuid not null, document_id uuid, type text, status text default 'queued', attempts int default 0, error text, created_at timestamptz default now(), finished_at timestamptz);
create table extracted_facts(id uuid primary key default gen_random_uuid(), document_id uuid references documents(id) on delete cascade, owner_id uuid not null, kind text, label text, value text, page int);
create table reminders(id uuid primary key default gen_random_uuid(), owner_id uuid not null, document_id uuid, label text, due_at timestamptz, approved_at timestamptz);
create table audit_logs(id uuid primary key default gen_random_uuid(), owner_id uuid not null, action text, document_id uuid, provider text, created_at timestamptz default now());
-- RLS: owner only
do $$ declare t text; begin foreach t in array array['documents','chunks','chats','api_keys','jobs','extracted_facts','reminders','audit_logs'] loop
 execute format('alter table %I enable row level security',t);
 execute format('create policy owner_all on %I for all using (owner_id = auth.uid()) with check (owner_id = auth.uid())',t);
end loop; end $$;
alter table profiles enable row level security;
create policy own_profile on profiles for all using (id = auth.uid()) with check (id = auth.uid());
alter table messages enable row level security;
create policy own_messages on messages for all using (exists(select 1 from chats c where c.id=chat_id and c.owner_id=auth.uid()));
