FROM postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325
# This image always starts as postgres; the root-to-postgres helper is unnecessary.
# Removing the vulnerable executable fixes the final filesystem instead of suppressing CVEs.
RUN rm /usr/local/bin/gosu
# Apply Alpine security fixes published after the pinned base image (see ADR-018).
RUN apk upgrade --no-cache
USER 70:70
HEALTHCHECK --interval=10s --timeout=3s --retries=5 CMD ["pg_isready", "-U", "postgres"]
