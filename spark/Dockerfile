FROM apache/spark:v3.2.3

# Switch to root to install dependencies and modify configurations
USER root

# Install build dependencies and Python 3.10 from source
RUN apt-get update && apt-get install -y \
    wget build-essential libssl-dev zlib1g-dev libncurses5-dev libncursesw5-dev \
    libreadline-dev libsqlite3-dev libgdbm-dev libdb5.3-dev libbz2-dev libexpat1-dev \
    liblzma-dev tk-dev libffi-dev \
 && wget https://www.python.org/ftp/python/3.10.13/Python-3.10.13.tgz \
 && tar xzf Python-3.10.13.tgz \
 && cd Python-3.10.13 \
 && ./configure --enable-optimizations \
 && make -j$(nproc) altinstall \
 && cd .. && rm -rf Python-3.10.13 Python-3.10.13.tgz \
 && ln -sf /usr/local/bin/python3.10 /usr/bin/python3 \
 && ln -sf /usr/local/bin/python3.10 /usr/bin/python3.10 \
 && /usr/local/bin/python3.10 -m pip install --upgrade pip \
 && ln -sf /usr/local/bin/pip3.10 /usr/bin/pip3 \
 && rm -rf /var/lib/apt/lists/*

RUN pip3 install pyspark==3.2.3 py4j

# Set up variables for library versions (Compatible with Spark 3.2)
ENV DELTA_VERSION=2.0.0
ENV ICEBERG_VERSION=1.4.3

# Download Delta Lake JARs
RUN wget -q https://repo1.maven.org/maven2/io/delta/delta-core_2.12/${DELTA_VERSION}/delta-core_2.12-${DELTA_VERSION}.jar -P /opt/spark/jars/ \
 && wget -q https://repo1.maven.org/maven2/io/delta/delta-storage/${DELTA_VERSION}/delta-storage-${DELTA_VERSION}.jar -P /opt/spark/jars/

# Download Apache Iceberg JAR
RUN wget -q https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-3.2_2.12/${ICEBERG_VERSION}/iceberg-spark-runtime-3.2_2.12-${ICEBERG_VERSION}.jar -P /opt/spark/jars/

# Ensure configuration and work directories exist with correct permissions
RUN mkdir -p /opt/spark/conf /opt/spark/work \
 && chown -R 185:185 /opt/spark/conf /opt/spark/work

# Revert back to the default spark user
USER 185