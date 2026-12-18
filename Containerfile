FROM archlinux:latest AS base

# do stuff that requires this arch container (larp larp larp larp)
RUN --mount=type=tmpfs,dst=/tmp \
    --mount=type=tmpfs,dst=/root \
    --mount=type=bind,src=build.sh,dst=/build.sh \
    bash /build.sh

FROM scratch AS final

# copy over source
COPY src /system_files/usr/lib/ambrunes

# copy over dsks and host-spawn
COPY --from=base /*.dsk /system_files/usr/lib/ambrunes/seeds/
COPY --from=base /usr/libexec/host-spawn /system_files/usr/libexec/

# copy over systemd services and launchers
COPY services /system_files/usr/lib/systemd
COPY scripts /system_files/usr/bin
