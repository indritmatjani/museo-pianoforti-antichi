-- struttura del database per il backend del sito web del museo

-- tabella utenti_staff: responsabile e operatori del museo
create table if not exists utenti_staff (
    id integer primary key autoincrement,
    nome text not null,
    email text not null unique,
    password_hash text not null,
    ruolo text not null check(ruolo in ('responsabile','operatore'))
);

-- tabella sessioni: il token è la chiave che il browser rimanda a ogni richiesta dopo il login
create table if not exists sessioni (
    token text primary key,
    utente_id integer not null,
    scade_il text not null,
    foreign key(utente_id) references utenti_staff(id) on delete cascade
);

-- tabella strumenti: la collezione di pianoforti
-- anno serve per mettere in ordine e filtri, datazione è una stringa libera per indicare il periodo storico 
create table if not exists strumenti (
    id integer primary key autoincrement,
    nome text not null,
    costruttore text not null,
    datazione text not null,
    paese text not null,
    anno integer not null check(anno between 1600 and 2000),
    descrizione text
);

-- eventi: visite guidate e concerti
create table if not exists eventi (
    id integer primary key autoincrement,
    titolo text not null,
    tipo text not null check(tipo in ('visita','concerto')),
    descrizione text,
    data text not null,   -- aaaa-mm-gg
    ora text not null,    -- hh:mm
    durata_minuti integer not null default 60 check(durata_minuti > 0),
    capienza integer not null check(capienza > 0)
);

-- prenotazioni: non si cancellano mai, cambia solo lo stato
create table if not exists prenotazioni (
    id integer primary key autoincrement,
    codice text not null unique,   -- es. ARQ-4F7K2
    evento_id integer not null,
    nome text not null,
    email text not null,
    persone integer not null check(persone between 1 and 6),
    note text,
    stato text not null default 'confermata' check(stato in ('confermata','presente','annullata')),
    creata_il text not null default (datetime('now','localtime')),
    foreign key(evento_id) references eventi(id)
);

-- indice su prenotazioni per velocizzare le query di ricerca per evento
create index if not exists index_evento_id on prenotazioni(evento_id);

-- feedback
create table if not exists feedback (
    id integer primary key autoincrement,
    prenotazione_id integer not null unique,
    voto integer not null check(voto between 1 and 5),
    commento text,
    creato_il text not null default (datetime('now','localtime')),
    foreign key(prenotazione_id) references prenotazioni(id)
);
