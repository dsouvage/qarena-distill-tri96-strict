/- Acceptance and finite score comparisons for two T-state instances. -/
namespace StrictT

def shift (v : Nat) (f : Nat → Nat) (x : Nat) := f x + f (x ^^^ v)

theorem swap (x y v : Nat) : (x ^^^ v) ^^^ y = (x ^^^ y) ^^^ v := by
  rw [Nat.xor_assoc, Nat.xor_comm v y, ← Nat.xor_assoc]

theorem cancel (x y v : Nat) : (x ^^^ v) ^^^ (y ^^^ v) = x ^^^ y := by
  rw [← Nat.xor_assoc, swap x y v, Nat.xor_assoc, Nat.xor_self, Nat.xor_zero]

-- A nonzero value of an atom gives a translation preserving all values.
def Atom (f : Nat → Nat) := ∀ x, f x ≠ 0 → ∀ y, f (x ^^^ y) = f y

inductive Cone : (Nat → Nat) → Prop where
  | atom {f} (h : Atom f) : Cone f
  | plus {f g} (a : Cone f) (b : Cone g) : Cone (fun x => f x + g x)
  | scale {f} (c : Nat) (a : Cone f) : Cone (fun x => c * f x)

theorem atomShift (v : Nat) {f : Nat → Nat} (h : Atom f) : Atom (shift v f) := by
  intro x hn y
  unfold shift at *
  by_cases hx : f x = 0
  · have he : f (x ^^^ v) ≠ 0 := by omega
    have h1 := h (x ^^^ v) he y
    have h2 := h (x ^^^ v) he (y ^^^ v)
    rw [swap x y v] at h1
    rw [cancel] at h2
    rw [h1, h2, Nat.add_comm]
  · rw [Nat.xor_assoc, h x hx y, h x hx (y ^^^ v)]

theorem coneShift (v : Nat) {f : Nat → Nat} (hf : Cone f) : Cone (shift v f) := by
  induction hf with
  | atom h => exact .atom (atomShift v h)
  | @plus f g _ _ ih jh =>
    have eq : shift v (fun x => f x + g x) =
        fun x => shift v f x + shift v g x := by
      funext x
      simp only [shift]
      omega
    rw [eq]
    exact .plus ih jh
  | @scale f c _ ih =>
    have eq : shift v (fun x => c * f x) = fun x => c * shift v f x := by
      funext x
      simp only [shift, Nat.mul_add]
    rw [eq]
    exact .scale c ih

theorem peak {f : Nat → Nat} (hf : Cone f) (x : Nat) : f x ≤ f 0 := by
  induction hf with
  | @atom f h =>
    by_cases hx : f x = 0
    · simp [hx]
    · have t := h x hx 0
      rw [Nat.xor_zero] at t
      exact Nat.le_of_eq t
  | plus _ _ ih jh => exact Nat.add_le_add ih jh
  | scale c _ ih => exact Nat.mul_le_mul_left c ih

-- We only track the stabilizer labels. Each input has h+1 clean
-- outcomes and one bad outcome. Normalize by (h+2)^columns.length.
def weight (h : Nat) : List Nat → Nat → Nat
  | [], x => if x = 0 then 1 else 0
  | v :: xs, x => (h+1) * weight h xs x + weight h xs (x ^^^ v)

theorem weightCone (h : Nat) (xs : List Nat) : Cone (weight h xs) := by
  induction xs with
  | nil =>
    apply Cone.atom
    intro x hn y
    by_cases hx : x = 0
    · simp [hx]
    · simp [weight, hx] at hn
  | cons v xs ih =>
    have eq : weight h (v :: xs) =
        fun x => h * weight h xs x + shift v (weight h xs) x := by
      funext x
      simp only [weight, shift, Nat.add_mul, Nat.one_mul]
      omega
    rw [eq]
    exact .plus (.scale h ih) (coneShift v ih)

theorem acceptanceShrinks (h : Nat) (xs : List Nat) (v : Nat) :
    weight h (v :: xs) 0 ≤ (h+2) * weight h xs 0 := by
  have hv := peak (weightCone h xs) v
  simp only [weight, Nat.add_mul, Nat.zero_xor, Nat.one_mul]
  omega

-- A harmful error of at most two flips produces a disjoint pairing.
theorem errorPair (low high bad : Nat)
    (order : low ≤ high) (limit : high ≤ 999^2 * low)
    (harm : low ≤ bad ∨ high ≤ bad) :
    low + high ≤ 998002 * bad := by omega

theorem excludesPairs (accepted bad : Nat) (positive : 0 < accepted)
    (paired : accepted ≤ 998002 * bad) (target : 1000000 * bad ≤ accepted) :
    False := by omega

-- No singleton or pair of the named inputs can be accepted.
def remaining (m den : Nat) :=
  den^m - m * (den-1)^(m-1) - (m*(m-1)/2) * (den-1)^(m-2)

-- Each histogram evaluated at num/den, multiplied by den^n.
abbrev Hist := List (Nat × Nat)
def poly (n num den : Nat) : Hist → Nat
  | [] => 0
  | (w,c) :: t => c * num^w * den^(n-w) + poly n num den t

def a4 := poly 44 499 500 [(0,1),(8,1),(12,1),(16,3),(20,22),(22,64),(24,27),(28,9)]
def b4 := poly 44 499 500 [
  (0,1),(7,2),(8,1),(12,1),(13,6),(14,18),(15,26),(16,36),(17,72),
  (18,96),(19,152),(20,217),(21,254),(22,284),(23,254),(24,217),
  (25,152),(26,96),(27,72),(28,36),(29,26),(30,18),(31,6),(32,1),
  (36,1),(37,2),(44,1)]

def competitors : List Hist := [
  [(0,1),(8,1),(16,3),(18,4),(20,28),(22,48),(24,27),(26,12),(28,4)],
  [(0,1),(12,2),(16,1),(18,12),(20,20),(22,40),(24,38),(26,12),(28,2)],
  [(0,1),(12,1),(16,3),(18,8),(20,28),(22,40),(24,28),(26,16),(28,3)],
  [(0,1),(14,2),(16,3),(18,6),(20,26),(22,46),(24,28),(26,10),(28,6)],
  [(0,1),(14,1),(16,4),(18,7),(20,29),(22,39),(24,27),(26,17),(28,3)],
  [(0,1),(16,3),(18,14),(20,24),(22,36),(24,32),(26,14),(28,4)],
  [(0,1),(16,3),(18,12),(20,30),(22,32),(24,28),(26,20),(28,2)],
  [(0,1),(16,3),(18,12),(20,26),(22,40),(24,28),(26,12),(28,6)],
  [(0,1),(16,3),(18,10),(20,32),(22,36),(24,24),(26,18),(28,4)],
  [(0,1),(16,1),(18,16),(20,28),(22,32),(24,30),(26,16),(28,4)]]

def a1 := poly 49 49 50 [(0,1),(8,5),(16,115),(24,1671),(32,256)]
def b1 := a1 + poly 49 49 50 [(49,1),(41,5),(33,115),(25,1671),(17,256)]
def a1' := poly 49 49 50 [(0,1),(8,14),(16,224),(24,3346),(32,511)]
def a1'' := poly 49 49 50 [(0,1),(8,32),(16,442),(24,6696),(32,1021)]

theorem fourWins : (competitors.all fun h => decide (poly 44 499 500 h < a4)) = true := by
  decide +kernel

theorem singleWins : a1' < 2*a1 ∧ a1'' < 4*a1 := by decide +kernel

theorem fourValid : 999999 * 16 * a4 ≤ 1000000 * b4 := by decide +kernel
theorem singleValid : 999999 * 2 * a1 ≤ 1000000 * b1 := by decide +kernel

theorem fourLarger :
    45 * 1000^45 * a4 > 44 * 128 * 500^44 * remaining 45 1000 := by decide +kernel
theorem singleLarger :
    50 * 100^50 * a1 > 49 * 2048 * 50^49 * remaining 50 100 := by decide +kernel

theorem costFour :
    11 * 128 * 500^44 * 0x3f0d157065519d4c706107d98e626ddd4d9c399e8078e28262d927253ab8a2479 =
    a4 * 0x2d4c6af0d92aeb0371a533ac5b19e555f2e1a0d9dbf81e3c8d8000000000000000 := by decide +kernel
theorem errorFour :
    (16 * a4 - b4) * 0xbe7f7cbd5ca34b88db90ce9a0bc62c6d32913c5cc8170f89a6626a95ec8bb73a0300ee7de9fb8bdd589000000000 =
    16 * a4 * 0x1b78c351f80684688ada4b924c6be2b8b10f12fed519fe5c9973e0a5cbfecf93e4b7f1d865670741f0d747f := by decide +kernel

theorem costSingle :
    49 * 2048 * 50^49 * 0xedb0230276cd7cb12c113e78be9d0825b37fe8fa55929 =
    a1 * 0x4a71fbfa53ed7ddda14147218e57048a34fef3100000000 := by decide +kernel
theorem errorSingle :
    (2 * a1 - b1) * 0xe4e29fd368f6deab19deaba970251bd1de6882e34e025c106d4bf9a8bdf5049020000000 =
    2 * a1 * 0x2e05da806bf6fc32f8713bb518de310954565b89ef894cf1199a72c98d1309fe9cf := by decide +kernel

end StrictT
