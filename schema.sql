create table if not exists projects (id text primary key, private_token text unique not null, name text not null,
  link text not null, description text not null, target_users text default '', plan_json text not null,
  last_model text default '', last_latency_ms integer default 0, created_at text not null);
create table if not exists outreach (id bigserial primary key, project_id text not null, who text not null,
  channel text not null, status text not null default 'sent', created_at text not null);
create table if not exists feedback (id bigserial primary key, project_id text not null, source text not null default 'tester_page',
  understood text default '', stuck_where text default '', use_again text default '', one_fix text not null, created_at text not null);
create table if not exists fix_list (id bigserial primary key, project_id text not null, rank_bucket text not null,
  issue text not null, quote_count integer not null default 1, quotes_json text not null, ai_suggestion text not null,
  status text not null default 'open');
alter table projects enable row level security;
alter table outreach enable row level security;
alter table feedback enable row level security;
alter table fix_list enable row level security;
