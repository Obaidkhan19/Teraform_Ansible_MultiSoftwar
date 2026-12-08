#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
pki=.local/pki
mkdir -p "$pki"
if [[ ! -e "$pki/ca.crt" && ! -e "$pki/ca.key" ]]; then
    openssl req -new -x509 -newkey rsa:3072 -nodes -days 1825 -sha256         -subj '/CN=Multi Hospital Lab CA'         -addext 'basicConstraints=critical,CA:TRUE,pathlen:0'         -addext 'keyUsage=critical,keyCertSign,cRLSign'         -keyout "$pki/ca.key" -out "$pki/ca.crt"
fi
test -s "$pki/ca.key" && test -s "$pki/ca.crt"
for hostname in $(jq -r '.[].hostname' .local/live-hospitals.json); do
    directory="$pki/$hostname"
    mkdir -p "$directory"
    if [[ -s "$directory/server.key" && -s "$directory/server.crt" ]] &&
        openssl x509 -in "$directory/server.crt" -noout -checkend 2592000 &&
        openssl verify -CAfile "$pki/ca.crt" -verify_hostname "$hostname" "$directory/server.crt"; then
        continue
    fi
    openssl req -new -newkey rsa:2048 -nodes -subj "/CN=$hostname"         -keyout "$directory/server.key.next" -out "$directory/server.csr"
    openssl x509 -req -in "$directory/server.csr" -CA "$pki/ca.crt" -CAkey "$pki/ca.key"         -days 180 -sha256 -out "$directory/server.crt.next" -extfile <(printf '%s\n'         'basicConstraints=critical,CA:FALSE' 'keyUsage=critical,digitalSignature,keyEncipherment'         'extendedKeyUsage=serverAuth' "subjectAltName=DNS:$hostname")
    mv "$directory/server.key.next" "$directory/server.key"
    mv "$directory/server.crt.next" "$directory/server.crt"
done
