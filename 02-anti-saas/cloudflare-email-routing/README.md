# Inspect email DNS

Install `dig` (Debian: `dnsutils`, Alpine: `bind-tools`). Run
`./verify_dns.sh bytesovereign.site` with a bare domain.
The system resolver supplies live MX and TXT answers. Only SPF TXT records are displayed.
Expect at least one non-null MX and exactly one SPF record. A failed lookup or missing
record returns nonzero. This checks record presence, not provider ownership, SPF
semantics, forwarding or delivery. Compare the values with your routing dashboard.
