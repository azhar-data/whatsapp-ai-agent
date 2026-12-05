FROM evoapicloud/evolution-api:latest

USER root

COPY --chown=1000:1000 hf_agent/ /evolution/hf_agent/

RUN sed -i 's/\r$//' /evolution/hf_agent/start.sh && \
    chmod +x /evolution/hf_agent/start.sh && \
    mkdir -p /evolution/instances /evolution/prisma /evolution/node_modules/.prisma && \
    chown -R 1000:1000 /evolution/instances /evolution/prisma /evolution/node_modules/.prisma /evolution/node_modules/@prisma && \
    chown 1000:1000 /evolution

USER 1000

ENV HOME=/home/node \
    SERVER_PORT=7860 \
    AGENT_PORT=3001

EXPOSE 7860

ENTRYPOINT []
CMD ["/bin/bash", "/evolution/hf_agent/start.sh"]
