# DGX Spark SSH Access

Use this command to SSH into the DGX Spark through the Oracle VM relay:

```bash
ssh -i /Users/om/.ssh/id_ed25519 \
  -o IdentitiesOnly=yes \
  -o HostKeyAlias=spark-1b8a-relay \
  -p 57325 \
  omp25@129.158.50.228
```

Connection details:

- DGX username: `omp25`
- Relay host: `129.158.50.228`
- Relay port: `57325`
- Host key alias: `spark-1b8a-relay`
- Local private key: `/Users/om/.ssh/id_ed25519`

The connection was verified with:

```bash
ssh -i /Users/om/.ssh/id_ed25519 \
  -o IdentitiesOnly=yes \
  -o HostKeyAlias=spark-1b8a-relay \
  -p 57325 \
  omp25@129.158.50.228 'whoami; hostname; pwd'
```

Expected output:

```text
omp25
spark-1b8a
/home/omp25
```
