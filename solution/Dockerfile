FROM python:3.13.7-alpine

WORKDIR /app

RUN apk add --no-cache curl && apk add --no-cache bash

COPY solution/requirements.txt requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

COPY solution/src ./src 
COPY solution/entry.sh .

ENV PYTHONPATH=/app/src
ENV SERVER_PORT=8080

RUN chmod +x entry.sh

EXPOSE 8080

ENTRYPOINT ["./entry.sh"]
