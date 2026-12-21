FROM postgres:19-alpine@sha256:6b82e2d3451fb17269ec8993e3aaad8e02f8d729c8c207a0a3cb83a3e938b6b8
# This image always starts as postgres; the root-to-postgres helper is unnecessary.
# Removing the vulnerable executable fixes the final filesystem instead of suppressing CVEs.
RUN rm /usr/local/bin/gosu
# Apply Alpine security fixes published after the pinned base image (see ADR-018).
RUN apk upgrade --no-cache
USER 70:70
HEALTHCHECK --interval=10s --timeout=3s --retries=5 CMD ["pg_isready", "-U", "postgres"]
