# Build the ordinary submission image first, then this optional RunPod workspace.
# The submission image keeps its protocol ENTRYPOINT; this image stays alive
# until the organizer or operator starts /app/src/benchmark_agent.py explicitly.
ARG SUBMISSION_IMAGE=triad-bluff-rehearsal:20261012
FROM ${SUBMISSION_IMAGE}
LABEL org.prism-tt.runpod="workspace"
ENTRYPOINT ["sleep"]
CMD ["infinity"]
