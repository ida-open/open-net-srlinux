# Messumgebung für SR Linux: Python mit gRPC, SSH-Client und Docker-CLI.
# Die Protokolldateien kommen aus openconfig/gnmi und openconfig/gnsi, je auf einen Commit gepinnt.
FROM docker:29-cli AS dockercli

FROM python:3.14-slim
ARG GNMI=a4e40e60426e5b30ce29fd8115809d2dbe47584f
ARG GNSI=adf98e1f3d18b568efc1f787e3c63447c088b9d7
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-client openssl iproute2 procps curl \
 && rm -rf /var/lib/apt/lists/*
COPY --from=dockercli /usr/local/bin/docker /usr/local/bin/docker
RUN pip install --no-cache-dir grpcio==1.86.1 grpcio-tools==1.86.1 protobuf==7.37.1
RUN set -e; P=/tmp/p/github.com/openconfig; \
    f() { mkdir -p "$(dirname "$P/$3")"; curl -sSfL -o "$P/$3" "https://raw.githubusercontent.com/openconfig/$1/$2"; }; \
    f gnmi/$GNMI proto/gnmi/gnmi.proto gnmi/proto/gnmi/gnmi.proto; \
    f gnmi/$GNMI proto/gnmi_ext/gnmi_ext.proto gnmi/proto/gnmi_ext/gnmi_ext.proto; \
    f gnsi/$GNSI pathz/pathz.proto gnsi/pathz/pathz.proto; \
    f gnsi/$GNSI authz/authz.proto gnsi/authz/authz.proto; \
    mkdir -p /opt/gen; cd /tmp/p; \
    python -m grpc_tools.protoc -I/tmp/p --python_out=/opt/gen --grpc_python_out=/opt/gen $(find github.com -name '*.proto'); \
    rm -rf /tmp/p
COPY *.py *.sh /messung/
WORKDIR /messung
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
