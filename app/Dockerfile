FROM python:3.12-alpine
ARG APP_VERSION=dev
LABEL org.bstu.course="RSIOT" \
      org.bstu.variant="12" \
      org.opencontainers.image.source="https://github.com/prokuror0/rsiot-lab7-gitops"
ENV PYTHONUNBUFFERED=1 \
    PORT=8092 \
    STU_VARIANT=12 \
    APP_VERSION=${APP_VERSION}
RUN adduser -D -u 10001 app
WORKDIR /app
COPY app.py .
USER 10001
EXPOSE 8092
CMD ["python", "app.py"]
