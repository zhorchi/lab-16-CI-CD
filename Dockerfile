FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    gazebo libgazebo-dev libprotobuf-dev protobuf-compiler g++ pkg-config python3 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /sim
COPY drive.cpp .
RUN g++ drive.cpp -o drive $(pkg-config --cflags --libs gazebo) -std=c++17
COPY run.py world.sdf ./
ENV GAZEBO_MODEL_DATABASE_URI="" GAZEBO_RESOURCE_PATH=/usr/share/gazebo-11
ENTRYPOINT ["python3","-u","run.py"]
