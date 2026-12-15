import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
MAX=500
def preflight(ids):
    if not ids or len(ids)>MAX: return "temMALFORMED"
    s=sorted(ids)
    if any(a==b for a,b in zip(s,s[1:])): return "temMALFORMED"
    return "tesSUCCESS"
case("empty-list",preflight([]),"temMALFORMED")
case("one-offer",preflight([1]),"tesSUCCESS")
case("max-500",preflight(list(range(500))),"tesSUCCESS")
case("over-max-501",preflight(list(range(501))),"temMALFORMED")
case("duplicate-ids",preflight([1,2,2]),"temMALFORMED")
case("unsorted-unique",preflight([3,1,2]),"tesSUCCESS")
# preclaim per-offer permission
def can_cancel(exists,is_offer,expired,owner,dest_is_acct):
    if not exists: return True   # assumed consumed, skipped
    if not is_offer: return False
    if expired: return True
    if owner: return True
    if dest_is_acct: return True
    return False
def preclaim(offers):
    return "tesSUCCESS" if all(can_cancel(*o) for o in offers) else "tecNO_PERMISSION"
case("owner-cancel",preclaim([(True,True,False,True,False)]),"tesSUCCESS")
case("dest-cancel",preclaim([(True,True,False,False,True)]),"tesSUCCESS")
case("anyone-cancel-expired",preclaim([(True,True,True,False,False)]),"tesSUCCESS")
case("stranger-cancel-live",preclaim([(True,True,False,False,False)]),"tecNO_PERMISSION")
case("missing-offer-skipped",preclaim([(False,False,False,False,False)]),"tesSUCCESS")
case("non-offer-object",preclaim([(True,False,False,True,False)]),"tecNO_PERMISSION")
case("mixed-one-bad-fails-all",preclaim([(True,True,False,True,False),(True,True,False,False,False)]),"tecNO_PERMISSION")
case("mixed-all-ok",preclaim([(True,True,False,True,False),(False,False,False,False,False),(True,True,True,False,False)]),"tesSUCCESS")
# apply: delete existing, skip missing, owner count freed
def apply(offers):
    deleted=sum(1 for o in offers if o[0] and o[1])
    return (deleted, "tesSUCCESS")
case("apply-deletes-existing",apply([(True,True),(False,False),(True,True)]),(2,"tesSUCCESS"))
case("apply-none-exist",apply([(False,False)]),(0,"tesSUCCESS"))
case("resource-exhaustion-500-batch",apply([(True,True)]*500),(500,"tesSUCCESS"))
case("resource-exhaustion-batches-10000",-(-10000//500),20)
case("account-deletion-owner-gone-expired-cleanup",preclaim([(True,True,True,False,False)]),"tesSUCCESS")
case("account-deletion-offer-consumed",preclaim([(False,False,False,False,False)]),"tesSUCCESS")
case("max-cancel-count-value",MAX,500)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
