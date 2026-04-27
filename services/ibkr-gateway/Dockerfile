FROM eclipse-temurin:21-jre

WORKDIR /gateway

COPY clientportal.gw/ ./

EXPOSE 5000

CMD ["bash", "bin/run.sh", "root/conf.yaml"]
