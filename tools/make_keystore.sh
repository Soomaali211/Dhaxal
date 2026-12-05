#!/usr/bin/env bash
# Creates YOUR release signing key. Run it on your own computer (needs Java's keytool).
# The key is what proves future updates come from you. BACK IT UP: if you lose it you can never update the app.
set -euo pipefail
OUT="${1:-dhaxal-release.jks}"
ALIAS="${2:-dhaxal}"
if [ -e "$OUT" ]; then echo "$OUT already exists; refusing to overwrite." >&2; exit 1; fi
PASS="$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9')"
keytool -genkeypair -v -keystore "$OUT" -alias "$ALIAS" -keyalg RSA -keysize 4096 -validity 10000 \
  -storepass "$PASS" -keypass "$PASS" -dname "CN=Xisaabiyaha Dhaxalka, O=Dhaxal, C=SO"
echo
echo "Keystore: $OUT   Alias: $ALIAS   Password (store AND key): $PASS"
echo "Save the file and the password in a password manager, then add these GitHub secrets"
echo "(Settings > Secrets and variables > Actions):"
echo "  ANDROID_KEYSTORE_BASE64   = $(base64 -w0 "$OUT" 2>/dev/null | cut -c1-12)...  (run: base64 -w0 $OUT)"
echo "  ANDROID_KEYSTORE_PASSWORD = $PASS"
echo "  ANDROID_KEY_ALIAS         = $ALIAS"
echo "  ANDROID_KEY_PASSWORD      = $PASS"
