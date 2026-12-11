apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ${stage}-${project}-${component}-storage-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
  volumeName: ${stage}-${project}-${component}-storage-pv
  storageClassName: managed-csi