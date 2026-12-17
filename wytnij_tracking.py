"""Opcjonalna rekonstrukcja wycinków z oryginalnego repozytorium SkillCorner.
python wytnij_tracking.py /sciezka/do/opendata-basketball
W repozytorium należy wcześniej wykonać git lfs pull.
"""
import gzip,json,sys,hashlib
from pathlib import Path

def extract(source, root):
    dest=root/'dane'/'ruch';dest.mkdir(exist_ok=True)
    manifest=[];context={}
    for path in sorted((source/'data'/'matches').glob('*/*_dynamic_events.json')):
        shots=json.loads(path.read_text())['shots']
        requests={}
        snippets={}
        for s in shots:
            if s.get('closestDefId') is None:continue
            snippets[s['id']]={'id':s['id'],'gameId':s['gameId'],'startFrame':s['startFrame'],
                               'shooterId':s['shooterId'],'defenderId':int(s['closestDefId']),'frames':[]}
            for frame in range(s['startFrame']-15,s['startFrame']+1):
                requests.setdefault(frame,[]).append(s['id'])
        tracking=path.with_name(path.name.replace('_dynamic_events.json','_tracking_data.jsonl.gz'))
        with gzip.open(tracking,'rt') as f:
            for line in f:
                row=json.loads(line)
                frame=row['frameIdx']
                if frame not in requests:continue
                players={int(p['playerId']):p for p in row['homePlayers']+row['awayPlayers'] if p.get('playerId') is not None}
                for sid in requests[frame]:
                    s=snippets[sid]
                    team=[]
                    for side,group in enumerate([row['homePlayers'],row['awayPlayers']]):
                        if len(group)!=5:break
                        for player in group:
                            xy=player.get('xyz')
                            if player.get('playerId') is None or not xy or None in xy[:2]:continue
                            team.append([int(player['playerId']),round(xy[0]*.3048,5),round(xy[1]*.3048,5),side,int(bool(player.get('isDetected')))])
                    context.setdefault(sid,[]).append(team)
                    s['frames'].append({'frame':frame,'period':row['period'],'gameClockStopped':row['gameClockStopped'],
                       'shooter':players.get(s['shooterId']),'defender':players.get(s['defenderId'])})
        target=dest/(str(shots[0]['gameId'])+'.jsonl.gz')
        with gzip.open(target,'wt',encoding='utf-8') as f:
            for s in snippets.values():f.write(json.dumps(s,separators=(',',':'))+'\n')
        sha=hashlib.sha256(tracking.read_bytes()).hexdigest()
        manifest.append({'gameId':shots[0]['gameId'],'tracking_sha256':sha,'tracking_bytes':tracking.stat().st_size,
                         'shots_with_defender_id':len(snippets),'snippet_file':target.name})
        print(shots[0]['gameId'],len(snippets),flush=True)
    (root/'dane'/'context.json').write_text(json.dumps(context,allow_nan=False))
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':
    extract(Path(sys.argv[1]),Path(__file__).resolve().parent)
