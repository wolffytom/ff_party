from prettytable import PrettyTable
from datetime import datetime, timedelta
import pytz
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--keywords',type=str,default='',required=False)
parser.add_argument('--neg_keywords',type=str,default='',required=False)
parser.add_argument('--duty_id',type=int,default=1006,required=False)
parser.add_argument('--datacenter',type=str,default='猫小胖',required=False)

args = parser.parse_args()

print ('keywords:', args.keywords)

server_time = pytz.timezone('Asia/Shanghai').localize(datetime.now())
print("服务器时间", server_time)

base_params = {'duty': args.duty_id, 'datacenter': args.datacenter}


keywords = [w for w in args.keywords.split(',') if w]
neg_keywords = [w for w in args.neg_keywords.split(',') if w]

print ("包含关键字:", keywords)
print ("屏蔽关键字:", neg_keywords)

role_name = {
        1: "T",
        2: "N",
        3: "D",
        0: "OTHER",
        }

base_jobs = {
        "CNJ": "幻术师", #
        "PGL": "格斗家",
        "LNC": "枪术师",
        "ARC": "弓箭手",
        "LGC": "枪术师",
        "THM": "咒术师",
        "ROG": "双剑", #
        "ACN": "秘书师", #
        }

job_e2short = {
        "PLD": "骑",
        "WAR": "战",
        "GNB": "枪",
        "DRK": "DK",

        "WHM": "白",
        "SCH": "学",
        "AST": "占",
        "SGE": "贤",

        "BLM": "黑魔(法)",
        "SMN": "召(法)",
        "RDM": "赤(法)",
        "PCT": "画(法)",

        "BRD": "诗(敏)",
        "DCN": "舞(敏)",
        "MCH": "机(敏)",

        "VPR": "蛇",
        "DRG": "龙",
        "NIN": "忍",
        "SAM": "盘",
        "RPR": "镰",
        "MNK": "僧",
        }

# api https://github.com/LittleNightmare/remote-party-finder/wiki/API-Usage
def query_listid(list_id):
    import requests
    url = "https://xivpf.littlenightmare.top/api/listing/{}".format(list_id)
    response = requests.get(url, timeout=5)
    assert 200 == response.status_code
    ret = response.json()
    return ret

def query_listings_onepage(params):
    import requests
    params = '&'.join(['{}={}'.format(k, params[k]) for k in params])
    url = "https://xivpf.littlenightmare.top/api/listings?"+params
    response = requests.get(url, timeout=5)
    assert 200 == response.status_code
    ret = response.json()
    return ret

def query_listings(params):
    new_params = {k: params[k] for k in params}
    new_params['per_page'] = 100
    ret_data = []
    for page_num in range(1, 10):
        new_params['page'] = page_num
        page_ret = query_listings_onepage(new_params)
        ret_data.extend(page_ret['data'])
        if page_ret['pagination']['total'] < new_params['per_page']:
            break
    return ret_data

def get_job_name(job_names):
    ret = []
    for eng_name in job_names.split(' '):
        if eng_name in job_e2short:
            ret.append(job_e2short[eng_name])
    return ' '.join(ret)

def to_bj_time(time_str):
    dt = datetime.fromisoformat(time_str)
    dt = dt.astimezone(pytz.timezone('Asia/Shanghai'))
    return dt

res = query_listings(base_params)
for line in res:
    intresting = False
    for keyword in keywords:
        if keyword in line['description']:
            intresting = True
            break
    for keyword in neg_keywords:
        if keyword in line['description']:
            intresting = False
            break
    if intresting:
        detail = query_listid(line['id'])
        slots = sorted(detail['slots'], key=lambda x: x['role_id'])
        has_slots = [slot for slot in slots if slot['filled']]
        waiting_slots = [slot for slot in slots if not slot['filled']]
        updated_at = to_bj_time(detail['updated_at'])
        updated_delay_minutes = int(((server_time-updated_at).total_seconds())/60)
        if updated_delay_minutes > 10:
            continue
        print (
                '已有{}'.format(len(has_slots)),  detail['description'],
                '{}@{}'.format(detail['name'], detail['home_world']),
                )
        print ( '数据刷新延迟(过大可能招募已失效):', updated_delay_minutes, '分')
        print ( '剩余时间:', int(detail['time_left']/60), '分')

        field_names = []
        row_has = []
        row_job = []
        for slot in slots:
            field_names.append(role_name[slot['role_id']])
            if slot['filled']:
                row_has.append('有')
                row_job.append(get_job_name(slot['job']))
            else:
                jobs = get_job_name(slot['job'])
                row_has.append(' ')
                if len(jobs.split(' ')) == 1:
                    row_job.append('锁?{}'.format(jobs))
                else:
                    row_job.append(' ')
        table = PrettyTable()
        table.field_names = []
        table.add_row(field_names)
        table.add_row(row_has)
        table.add_row(row_job)
        table.header = False
        print (table)
        print ('='*50)
