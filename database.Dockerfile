FROM postgres@sha256:4ea94de574c17f0372722806c949757050fbb1cd7648410fe45d6bba275cc00e
# This image always starts as postgres; the root-to-postgres helper is unnecessary.
# Removing the vulnerable executable fixes the final filesystem instead of suppressing CVEs.
RUN rm /usr/local/bin/gosu
# Apply Alpine security fixes published after the pinned base image (see ADR-018).
RUN apk upgrade --no-cache
USER 70:70
HEALTHCHECK --interval=10s --timeout=3s --retries=5 CMD ["pg_isready", "-U", "postgres"]
