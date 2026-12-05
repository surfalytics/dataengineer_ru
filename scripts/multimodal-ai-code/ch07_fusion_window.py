# Fusion по event time: берём самый свежий замер того же участка, не новее кадра
frames = [("t1", "P1", 46_100), ("t2", "P1", 46_600), ("t3", "P1", 47_100), ("t4", "P3", 47_100)]
soil = [("s1", "P1", 46_000), ("s2", "P1", 47_000)]
WINDOW_MS = 500

for frame_id, plot, ts in frames:
    older = [(ts - s_ts, s_id) for s_id, s_plot, s_ts in soil if s_plot == plot and s_ts <= ts]
    gap, s_id = min(older, default=(None, None))
    if gap is not None and gap <= WINDOW_MS:
        print(f"{frame_id}: fused с {s_id}, align_gap = {gap} мс")
    elif gap is None:
        print(f"{frame_id}: vision-only (замеров нет)")
    else:
        print(f"{frame_id}: vision-only (замер {s_id} старше окна: {gap} мс)")
