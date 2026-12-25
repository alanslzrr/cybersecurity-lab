. /scenarios/run.sh
mkdir -p /tmp/release && cd /tmp/release || exit 1
printf 'sku,price\nBR-1001,129.00\n' > prices.csv
printf '#!/bin/sh\necho "Installing Brisa client 1.4"\n' > install.sh
exec 3>&1
part() { exec > "/evidence/$1"; }
part 4.4-integrity.txt
say "Baseline of the published files"
run "sha256sum install.sh prices.csv > SHA256SUMS && cat SHA256SUMS"
say "The installer is modified without changing its size"
run "wc -c install.sh"
run "sed -i 's/1.4/1.5/' install.sh && wc -c install.sh"
run "sha256sum -c SHA256SUMS"
say "Whoever changes the file can also change the baseline"
run "sha256sum install.sh prices.csv > SHA256SUMS && sha256sum -c SHA256SUMS"
say "A signature closes that gap"
run "sed -i 's/1.5/1.4/' install.sh && sha256sum install.sh prices.csv > SHA256SUMS"
run "openssl genpkey -algorithm ed25519 -out release.key && openssl pkey -in release.key -pubout -out release.pub"
run "openssl pkeyutl -sign -inkey release.key -rawin -in SHA256SUMS -out SHA256SUMS.sig"
run "openssl pkeyutl -verify -pubin -inkey release.pub -rawin -in SHA256SUMS -sigfile SHA256SUMS.sig"
run "sed -i 's/1.4/1.5/' install.sh && sha256sum install.sh prices.csv > SHA256SUMS"
run "openssl pkeyutl -verify -pubin -inkey release.pub -rawin -in SHA256SUMS -sigfile SHA256SUMS.sig"
part 4.5-encryption.txt
printf 'supplier,iban\nAlto,ES00 0000 0000 0000 0000 0000\n' > suppliers.csv
say "Encoding is not encryption"
run "base64 -w0 suppliers.csv; echo"
run "base64 -w0 suppliers.csv | base64 -d"
say "Symmetric encryption with a derived key"
run "openssl rand -hex 32 > session.key && wc -c session.key"
run "openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt -in suppliers.csv -out suppliers.enc -pass file:session.key"
run "head -c 8 suppliers.enc; echo; xxd -l 32 suppliers.enc 2>/dev/null || od -An -tx1 -N32 suppliers.enc"
run "openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in suppliers.enc -pass pass:wrong 2>&1 >/dev/null | head -1"
say "The session key travels encrypted with the public key of the recipient"
run "openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out finance.key 2>/dev/null && openssl pkey -in finance.key -pubout -out finance.pub"
run "openssl pkeyutl -encrypt -pubin -inkey finance.pub -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256 -in session.key -out session.key.enc && wc -c session.key.enc"
run "rm session.key suppliers.csv && ls"
say "Recovery by the recipient"
run "openssl pkeyutl -decrypt -inkey finance.key -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256 -in session.key.enc -out session.key"
run "openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in suppliers.enc -pass file:session.key"
