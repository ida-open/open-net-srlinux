# Abbilder der Messung, fest über ihren Digest.
declare -A SRL=([26.7.2]=sha256:0096fe3ebcafabb7253492e2060425fe027a168e0e066766d1e85efbb0b48be8 [26.3.3]=sha256:85c90ce308ebe1cce69f27461e9eacae684eaccf08b0c6e29459739d49793c8e)
GNMIC=ghcr.io/openconfig/gnmic@sha256:b93295aed11b06ff18b1825c9fbc1772a9593b6f7494d0e1244340f09050147c
BILD=ghcr.io/nokia/srlinux@${SRL[$VER]:?Version ohne Digest in bilder.sh}
