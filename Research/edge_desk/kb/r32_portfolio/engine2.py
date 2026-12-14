import numpy as np
RULES = {0: dict(target=3000.0, mll=2000.0, cap=2000.0, fee=49.0, act=149.0), 1: dict(target=9000.0, mll=4500.0, cap=5000.0, fee=199.0, act=149.0)}

def boot_idx(rng, P, T, D, block=5):
    nb = -(-T // block)
    st = rng.integers(0, D - block + 1, (P, nb))
    return (st[:, :, None] + np.arange(block)).reshape(P, -1)[:, :T]

def run(pn, lw, P, T, nslots=1, base_type=0, switch_after=None, wallet0=np.inf, budget=0.0, sweep=False,
        cps=(252,), track_first=False, monthly=False, split_fund=0.20, dpm=21):
    """pn, lw: dict type -> arrays [P,T] of daily dollar pnl and lowest point after trade closes (<=0), already clipped by DLL.
    Returns dict. Vectorised over paths and slots."""
    S = nslots
    MLL = np.array([RULES[0]["mll"], RULES[1]["mll"]]); TGT = np.array([RULES[0]["target"], RULES[1]["target"]])
    CAP = np.array([RULES[0]["cap"], RULES[1]["cap"]]); FEE = np.array([RULES[0]["fee"], RULES[1]["fee"]]); ACT = np.array([RULES[0]["act"], RULES[1]["act"]])
    active = np.zeros((P, S), bool); phase = np.zeros((P, S), np.int8); typ = np.zeros((P, S), np.int8)
    bal = np.zeros((P, S)); floor = np.zeros((P, S)); peak = np.zeros((P, S)); best = np.zeros((P, S)); target = np.zeros((P, S))
    locked = np.zeros((P, S), bool); win = np.zeros((P, S)); cn = np.zeros((P, S)); lockwk = -np.ones((P, S), int)
    first = np.zeros((P, S), bool); age = np.zeros((P, S), int); paidflag = np.zeros((P, S), bool)
    n_pass = np.zeros(P); n_firstpay = np.zeros(P); n_abandon = np.zeros(P)
    fund = np.zeros(P); wallet = np.full(P, float(wallet0)); cum_pay = np.zeros(P); cum_fee = np.zeros(P); npay = np.zeros(P); nbuy = np.zeros(P)
    fee_wallet = np.zeros(P); fee_fund = np.zeros(P); pay_total_net = np.zeros(P)
    res1 = np.zeros(P, int); pass_day = np.full(P, -1); xfa_start = np.full(P, -1); xfa_fail = np.full(P, -1)
    nmon = T // dpm
    b_in = np.zeros((P, nmon)); c_in = np.zeros((P, nmon)); fw_m = np.zeros((P, nmon)); snaps = {}
    started = False
    def buy(mask_paths, slot, t):
        nonlocal fund, wallet
        # mask_paths: bool [P]; slot: int [P]
        tnew = np.where((switch_after is not None) & (npay >= (switch_after or 0)), 1, base_type) if switch_after is not None else np.full(P, base_type)
        return tnew
    for t in range(T):
        wk = t // 5
        # month start budget
        if t % dpm == 0 and budget > 0 and t > 0: wallet = wallet + budget
        if t == 0 and budget > 0: wallet = wallet + budget
        # ---- purchases (before trading that day)
        for _ in range(S):
            idle = ~active
            has = idle.any(1)
            if not has.any(): break
            tnew = np.full(P, base_type) if switch_after is None else np.where(npay >= switch_after, 1, base_type)
            fee = FEE[tnew]
            anyact = active.any(1)
            c1 = has & ((fund >= 2 * fee) | (~anyact & (fund >= fee)))
            c2 = has & ~c1 & ~anyact & (wallet >= fee)
            b = c1 | c2
            if not b.any(): break
            sl = idle.argmax(1)
            pi = np.where(b)[0]; si = sl[pi]
            active[pi, si] = True; phase[pi, si] = 0; typ[pi, si] = tnew[pi]
            bal[pi, si] = 0; floor[pi, si] = -MLL[tnew[pi]]; peak[pi, si] = 0; best[pi, si] = 0; target[pi, si] = TGT[tnew[pi]]
            age[pi, si] = 0; paidflag[pi, si] = False; locked[pi, si] = False; win[pi, si] = 0; cn[pi, si] = 0; lockwk[pi, si] = -1
            first[pi, si] = (nbuy[pi] == 0)
            f = fee[pi]; 
            m1 = c1[pi]
            fund[pi] -= np.where(m1, f, 0.0); wallet[pi] -= np.where(~m1, f, 0.0)
            fee_fund[pi] += np.where(m1, f, 0.0); fee_wallet[pi] += np.where(~m1, f, 0.0)
            cum_fee[pi] += f; nbuy[pi] += 1
        # ---- trading
        ty = typ
        if 1 in pn:
            pnl = np.where(ty == 1, pn[1][:, t:t + 1], pn[0][:, t:t + 1]) if 0 in pn else np.repeat(pn[1][:, t:t + 1], S, 1)
            low = np.where(ty == 1, lw[1][:, t:t + 1], lw[0][:, t:t + 1]) if 0 in lw else np.repeat(lw[1][:, t:t + 1], S, 1)
        else:
            pnl = np.repeat(pn[0][:, t:t + 1], S, 1); low = np.repeat(lw[0][:, t:t + 1], S, 1)
        mll = MLL[ty]
        comb = active & (phase == 0)
        xf = active & (phase == 1) & (lockwk != wk)
        run_ = comb | xf
        breach = run_ & ((bal + low) <= floor)
        ok = run_ & ~breach
        bal = np.where(ok, bal + pnl, bal)
        # combine
        cbest = comb & ok
        best = np.where(cbest, np.maximum(best, pnl), best)
        target = np.where(cbest, np.maximum(TGT[ty], best / 0.55), target)
        up = cbest & (bal > peak)
        peak = np.where(up, bal, peak)
        floor = np.where(up, np.minimum(np.maximum(floor, peak - mll), 0.0), floor)
        passed = cbest & (bal >= target)
        # xfa
        xok = xf & ok
        up2 = xok & ~locked & (bal > peak)
        peak = np.where(up2, bal, peak)
        floor = np.where(up2, np.maximum(floor, peak - mll), floor)
        lk = up2 & (floor >= 0)
        floor = np.where(lk, 0.0, floor); locked = locked | lk
        win = np.where(xok, win + (pnl >= 150.0), win)
        cn = np.where(xok, cn + pnl, cn)
        elig = xok & (win >= 5) & (cn > 0)
        amt = np.minimum(CAP[ty], 0.5 * bal)
        pay = elig & (amt >= 125.0)
        amt = np.where(pay, amt, 0.0)
        bal = bal - amt; floor = np.where(pay, 0.0, floor); locked = locked | pay
        win = np.where(pay, 0, win); cn = np.where(pay, 0, cn); lockwk = np.where(pay, wk, lockwk)
        net_amt = 0.9 * amt
        n_firstpay += (pay & ~paidflag).sum(1); paidflag = paidflag | pay
        # track first account
        if track_first:
            f_c_fail = breach & first & (phase == 0); f_pass = passed & first
            f_x_fail = breach & first & (phase == 1)
            r_f = f_c_fail.any(1); res1[r_f & (res1 == 0)] = -1
            pp = f_pass.any(1); sel = pp & (res1 == 0); res1[sel] = 1; pass_day[sel] = t; xfa_start[sel] = t
            xx = f_x_fail.any(1); sel = xx & (xfa_fail < 0); xfa_fail[sel] = t
            first = first & ~breach
        # payouts bookkeeping
        tot = net_amt.sum(1)
        if tot.any():
            npay += pay.sum(1); cum_pay += tot
            feeref = (FEE[base_type] + ACT[base_type]) if switch_after is None else (FEE + ACT)[np.where(npay >= switch_after, 1, base_type)]
            tofund = np.where(fund < 2 * feeref, tot, split_fund * tot)
            fund += tofund
            if monthly:
                b_in[:, min(t // dpm, nmon - 1)] += tot - tofund
        # transitions
        active = active & ~breach
        phase = np.where(passed, 1, phase)
        for arr, v in ((bal, 0.0), (peak, 0.0), (best, 0.0), (win, 0.0), (cn, 0.0)):
            arr[passed] = v
        floor = np.where(passed, -mll, floor); locked = locked & ~passed; lockwk = np.where(passed, -1, lockwk)
        # monthly subscription on open combines, activation on pass
        age = np.where(active & (phase == 0) & ~passed, age + 1, age)
        n_pass += passed.sum(1)
        for sl_ in range(S):
            need = np.zeros(P)
            ch = active[:, sl_] & (phase[:, sl_] == 0) & (age[:, sl_] > 0) & (age[:, sl_] % 21 == 0)
            need += np.where(ch, FEE[typ[:, sl_]], 0.0) + np.where(passed[:, sl_], ACT[typ[:, sl_]], 0.0)
            if need.any():
                cf = fund >= need; cw = ~cf & (wallet >= need); bad = (need > 0) & ~cf & ~cw
                fund -= np.where(cf, need, 0.0); wallet -= np.where(cw, need, 0.0)
                fee_fund += np.where(cf, need, 0.0); fee_wallet += np.where(cw, need, 0.0); cum_fee += np.where(cf | cw, need, 0.0)
                active[bad, sl_] = False; n_abandon += bad
        if sweep and (t % dpm == dpm - 1):
            ex = np.maximum(wallet - 2 * FEE[base_type], 0.0)
            wallet = wallet - ex
            if monthly: c_in[:, min(t // dpm, nmon - 1)] += ex
        if monthly and (t % dpm == dpm - 1) and t // dpm < nmon: fw_m[:, t // dpm] = fund + wallet
        if (t + 1) in cps:
            snaps[t + 1] = dict(net=cum_pay - cum_fee, pay=cum_pay.copy(), fee=cum_fee.copy(), npay=npay.copy(), nbuy=nbuy.copy(), alive=active.sum(1))
    return dict(snaps=snaps, res1=res1, pass_day=pass_day, xfa_start=xfa_start, xfa_fail=xfa_fail, b_in=b_in, c_in=c_in, fw_m=fw_m, fund=fund, wallet=wallet,
                cum_pay=cum_pay, n_pass=n_pass, n_firstpay=n_firstpay, n_abandon=n_abandon, cum_fee=cum_fee, fee_wallet=fee_wallet, fee_fund=fee_fund, npay=npay, alive=active.sum(1))
