# Generates monitoring/05-grafana-dashboard.yaml: a ConfigMap the Grafana sidecar loads (label grafana_dashboard).
import json, os
DS = {'type': 'prometheus', 'uid': 'prometheus'}
pid = 0
def panel(kind, title, x, y, w, h, targets, unit=None, thresholds=None, extra=None, axis=None, novalue=None, names=False):
    global pid; pid += 1
    p = {'id': pid, 'type': kind, 'title': title, 'datasource': DS, 'gridPos': {'x': x, 'y': y, 'w': w, 'h': h},
         'targets': [{'datasource': DS, 'expr': e, 'legendFormat': l, 'refId': chr(65 + i),
                      **({'instant': True, 'format': 'table'} if kind == 'table' else {}),
                      **({'instant': True} if kind == 'stat' else {})}
                     for i, (e, l) in enumerate(targets)],
         'fieldConfig': {'defaults': {}, 'overrides': []}, 'options': {}}
    d = p['fieldConfig']['defaults']
    if unit: d['unit'] = unit
    if thresholds:
        d['thresholds'] = {'mode': 'absolute', 'steps': [{'color': c, 'value': v} for v, c in thresholds]}
        d['color'] = {'mode': 'thresholds'}
    if axis: d.update(axis)
    if novalue: d['noValue'] = novalue
    if kind == 'stat':
        p['options'] = {'colorMode': 'background', 'graphMode': 'none', 'textMode': 'value_and_name' if names else 'auto',
                        'reduceOptions': {'calcs': ['lastNotNull']}}
    if kind == 'timeseries':
        d['custom'] = {'lineWidth': 2, 'fillOpacity': 10, 'showPoints': 'never'}
        if thresholds: d['custom']['thresholdsStyle'] = {'mode': 'dashed'}; d['color'] = {'mode': 'palette-classic'}
        p['options'] = {'legend': {'displayMode': 'list', 'placement': 'bottom'}, 'tooltip': {'mode': 'multi'}}
    if extra: p.update(extra)
    return p

NS = 'namespace="cats-dogs-prod"'
WEB = f'{NS},container="web"'
CPU = f'sum by (pod) (rate(container_cpu_usage_seconds_total{{{WEB}}}[1m]))'
CPU_LIM = f'sum by (pod) (kube_pod_container_resource_limits{{{WEB},resource="cpu"}})'
MEM = f'sum by (pod) (container_memory_working_set_bytes{{{WEB}}})'
MEM_LIM = f'sum by (pod) (kube_pod_container_resource_limits{{{WEB},resource="memory"}})'
AVAIL = f'kube_deployment_status_replicas_available{{{NS},deployment="cats-vs-dogs"}}'
G, R, O, B = 'green', 'red', 'orange', 'blue'
panels = [
  panel('stat', 'Pods available', 0, 0, 4, 4, [(f'sum({AVAIL}) or vector(0)', '')], thresholds=[(None, R), (1, O), (2, G)]),
  panel('stat', 'Requests / sec', 4, 0, 4, 4, [(f'sum(rate(http_requests_total{{{NS}}}[1m])) or vector(0)', '')], unit='reqps', thresholds=[(None, B)]),
  panel('stat', 'Max CPU (% of limit)', 8, 0, 4, 4, [(f'max({CPU} / {CPU_LIM}) or vector(0)', '')], unit='percentunit', thresholds=[(None, G), (0.6, O), (0.8, R)]),
  panel('stat', 'Max memory', 12, 0, 4, 4, [(f'max({MEM}) or vector(0)', '')], unit='bytes', thresholds=[(None, G), (100 * 1024 * 1024, O)]),
  panel('stat', 'Firing alerts', 16, 0, 4, 4, [(f'count(ALERTS{{alertstate="firing",{NS},alertname=~"CatsVsDogs.*"}}) or vector(0)', '')], thresholds=[(None, G), (1, R)]),
  panel('stat', 'Version live', 20, 0, 4, 4, [(f'count by (version) (cvd_app_info{{{NS}}})', 'v{{version}}')], thresholds=[(None, B)], names=True),

  panel('timeseries', 'Request rate by route', 0, 4, 12, 8, [(f'sum by (route) (rate(http_requests_total{{{NS}}}[1m]))', '{{route}}')], unit='reqps', axis={'min': 0}),
  panel('timeseries', 'Pods available vs desired', 12, 4, 12, 8,
        [(AVAIL, 'available'), (f'kube_deployment_spec_replicas{{{NS},deployment="cats-vs-dogs"}}', 'desired')], axis={'min': 0, 'decimals': 0}),

  panel('timeseries', 'CPU per pod (limit 250m, alert at 80%)', 0, 12, 12, 8,
        [(CPU, '{{pod}}'), (f'max({CPU_LIM})', 'limit'), (f'max({CPU_LIM}) * 0.8', 'alert threshold (80%)')], unit='cores', axis={'min': 0}),
  panel('timeseries', 'Memory per pod (limit 128Mi, alert at 80%)', 12, 12, 12, 8,
        [(MEM, '{{pod}}'), (f'max({MEM_LIM})', 'limit'), (f'max({MEM_LIM}) * 0.8', 'alert threshold (80%)')], unit='bytes', axis={'min': 0}),

  panel('timeseries', 'Latency p95 by route', 0, 20, 12, 8,
        [(f'histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket{{{NS}}}[1m])))', '{{route}}')], unit='s', axis={'min': 0}),
  panel('timeseries', 'Votes per minute', 12, 20, 12, 8,
        [(f'sum by (animal) (rate(cvd_votes_total{{{NS}}}[1m])) * 60', '{{animal}}')], axis={'min': 0}),

  panel('table', 'Alerts (pending and firing)', 0, 28, 24, 7, [(f'ALERTS{{{NS},alertname=~"CatsVsDogs.*"}}', '')], novalue='No alerts pending or firing',
        extra={'transformations': [{'id': 'organize', 'options': {
            'excludeByName': {'Time': True, 'Value': True, '__name__': True, 'namespace': True, 'container': True, 'endpoint': True,
                              'instance': True, 'job': True, 'service': True, 'prometheus': True, 'team': True},
            'indexByName': {'alertname': 0, 'alertstate': 1, 'severity': 2, 'pod': 3}}}]}),
]
dash = {'uid': 'cats-vs-dogs', 'title': 'Cats vs Dogs – Production', 'tags': ['cats-vs-dogs', 'ete'], 'timezone': 'browser',
        'refresh': '10s', 'time': {'from': 'now-30m', 'to': 'now'}, 'schemaVersion': 41, 'version': 1, 'panels': panels}
body = json.dumps(dash, indent=1)
yaml = ('# Q2.b: Grafana dashboard, loaded by the Grafana sidecar (label grafana_dashboard).\n'
        '# Generated by scripts/make_dashboard.py\n'
        'apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: cats-vs-dogs-dashboard\n  namespace: monitoring\n'
        '  labels:\n    grafana_dashboard: "1"\ndata:\n  cats-vs-dogs.json: |\n'
        + '\n'.join('    ' + l for l in body.split('\n')) + '\n')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'monitoring', '05-grafana-dashboard.yaml')
open(out, 'w').write(yaml); print(os.path.normpath(out), len(panels), 'panels')
