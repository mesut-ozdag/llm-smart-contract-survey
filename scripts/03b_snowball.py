"""Replay the two citation iterations using archived metadata, flags and decisions."""
from collections import Counter
from common import DATA, RESULTS, read_csv, write_csv, STAGES, norm
s = DATA / 'snowball'
def read(name):
    return read_csv(s / (name + '.csv'))
initial = [v for v in read_csv(RESULTS / 'included_studies.csv') if not v['id'].startswith('S')]
assert len(initial)==436
seeds, edges, candidates, reviews, additions = [read(f) for f in ('seeds','edges','candidates','reviews','additions')]
assert {v['id'] for v in initial} == {v['study_id'] for v in seeds if v['iteration']=='1'}
assert {v['id'] for v in additions} == {v['study_id'] for v in seeds if v['iteration']=='2'}
assert len({v['openalex_id'] for v in candidates}) == len(candidates) == 7090
seen = set()
for iteration in ('1','2'):
    rows = [x for x in candidates if x['iteration']==iteration]
    links = [x for x in edges if x['iteration']==iteration and x['metadata_retrieved']=='1']
    back, forward = [{x['related_openalex'] for x in links if x['direction']==d} for d in ['backward','forward']]
    assert (back | forward) - seen == {x['openalex_id'] for x in rows}
    seen.update(back | forward)
    for x in rows:
        k = x['openalex_id']
        assert x['direction']==('both' if k in back & forward else 'backward' if k in back else 'forward')
        if x['filter']=='previous':
            continue  # identity match saved at extraction time
        kind = 'screen'
        if not '2022-11-01' <= x['publication_date'] <= '2026-12-23':
            kind = 'date'
        elif x['retracted']=='1' or x['type'] not in ('article','conference-paper','book-chapter','preprint','review'):
            kind = 'type'
        elif any(x[f+'_hit']=='0' for f in ('contract','model','task')):
            kind = 'terms'
        assert x['filter']==kind, k
    print('iteration',iteration, 'backward',len(back),'forward',len(forward),'new',len(rows),Counter(v['filter'] for v in rows))
assert {v['openalex_id'] for v in candidates if v['filter']=='screen'}=={v['openalex_id'] for v in reviews}
assert {v['new_id'] for v in candidates if v['decision']=='included'}=={v['study_id'] for v in reviews if v['decision']=='included'}=={v['id'] for v in additions}
# Confirm the final screening log agrees with the recorded author review.
assert len(reviews) == 48 and all(v["author_verification"] == "Confirmed" for v in reviews)
decisions = {v["openalex_id"]: v["decision"] for v in candidates if v["filter"] == "screen"}
assert all(decisions[v["openalex_id"]] == v["decision"] for v in reviews)
stages = {v["id"]: v["stage"] for v in additions}
assert len(stages) == 12 and sum(v["decision"] != "included" for v in reviews) == 36
assert all(stages[v["study_id"]] == v["stage"] for v in reviews if v["decision"] == "included")
mapped = initial+additions
assert len({norm(v['title']) for v in mapped})==len(mapped)==448
assert all(v['stage'] in STAGES for v in mapped)
write_csv(RESULTS / 'included_studies.csv', list(initial[0]), [list(v.values()) for v in mapped])
print('Map:',len(mapped), Counter(x['first_year'] for x in mapped),Counter(x['stage'] for x in mapped))
