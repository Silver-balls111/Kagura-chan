CREATE TABLE IF NOT EXISTS "homework" ("date" TEXT, "subject" TEXT, "party" TEXT DEFAULT 'Both', "description" TEXT);
CREATE TABLE IF NOT EXISTS "chat_context" ("channel_id" INT, "interaction_id" TEXT) STRICT;
