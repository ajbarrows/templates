# R environment for this project. container/run builds it (tagged by a hash of this
# file and the install scripts) and rebuilds when they change. Keep the base image in
# step with apptainer.def.
FROM ROCKER_IMAGE

COPY install.sh packages.R /tmp/container/
RUN bash /tmp/container/install.sh && rm -rf /tmp/container
