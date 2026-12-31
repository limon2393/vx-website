"""Read a mysqldump file into {table: [row dicts]} without a MySQL server."""
import re
def rows(sql):
    out={}
    for m in re.finditer(r'INSERT INTO `(\w+)` \((.*?)\) VALUES ',sql):
        cols=re.findall(r'`(\w+)`',m[2]); i=m.end(); L=out.setdefault(m[1],[])
        while True:
            assert sql[i]=='('; i+=1; vals=[]
            while True:
                if sql[i]=="'":
                    i+=1; b=[]
                    while True:
                        c=sql[i]
                        if c=='\\': b.append({'n':'\n','r':'\r','t':'\t','0':'\0'}.get(sql[i+1],sql[i+1])); i+=2
                        elif c=="'":
                            if sql[i+1]=="'": b.append("'"); i+=2
                            else: i+=1; break
                        else: b.append(c); i+=1
                    vals.append(''.join(b))
                else:
                    j=i
                    while sql[j] not in ',)': j+=1
                    v=sql[i:j]; vals.append(None if v=='NULL' else v); i=j
                if sql[i]==',': i+=1; continue
                break
            i+=1; L.append(dict(zip(cols,vals)))
            if sql[i]==';': break
            i+=1
            while sql[i] in '\r\n ': i+=1
    return out
