#!/usr/bin/env bash
# Regressionstest: kör alla attacker och misslyckas om någon av dem lyckas.
# Används i CI-pipelinen mot den åtgärdade versionen.
set -u
UT=$(bash "$(dirname "$0")/testa_attacker.sh" "${1:?Ange port}")
echo "$UT"
if echo "$UT" | grep -E -q 'borttagen|angripare@|"role":"admin"|reset successfully|createdAt'; then
  echo "FEL: minst en attack lyckades"; exit 1
fi
ANTAL=$(echo "$UT" | grep -c -E 'Inloggning krävs|Invalid email or password')
if [ "$ANTAL" -ne 7 ]; then
  echo "FEL: väntade 7 stoppade attacker, fick $ANTAL"; exit 1
fi
echo "OK: alla 7 attacker stoppades"
