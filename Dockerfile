FROM python:3.12-slim
RUN useradd --system --no-create-home app
WORKDIR /srv
COPY app/server.py .
# COPY keeps the host file's permissions; make sure the non-root user can read it
RUN chmod 0644 /srv/server.py
USER app
EXPOSE 8080
CMD ["python", "-u", "server.py"]
