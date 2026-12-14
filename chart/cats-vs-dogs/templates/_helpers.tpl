{{- define "cvd.name" -}}{{ .Release.Name }}{{- end -}}
{{- define "cvd.labels" -}}
app.kubernetes.io/name: cats-vs-dogs
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Values.image.tag | quote }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end -}}
{{- define "cvd.selector" -}}
app: cats-vs-dogs
release: {{ .Release.Name }}
{{- end -}}
{{- define "cvd.redisEnv" -}}
- name: REDIS_PASSWORD
  valueFrom: { secretKeyRef: { name: {{ include "cvd.name" . }}-db, key: REDIS_PASSWORD } }
{{- end -}}
