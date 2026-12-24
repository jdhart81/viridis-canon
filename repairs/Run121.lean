import certificates.«Run-121».VERIFICATION_CANDIDATE

/-! Supplement for outside report #164 (Agwstin) on Run-121: witnesses for C3 and C4 stated on the
run's own quantities and obtained by applying the certified theorems. -/

namespace Viridis.Run121.Repair

/-- C3 on the fair XOR law: at cost `1/2` the information condition holds, at cost `2` it fails. -/
theorem cost_criterion_witness :
    mutualInfoBits pfour (fun ω => ω.1) (fun ω => ω.2) + 1 / 2
      < condMutualInfoBits pfour (fun ω => ω.1) (fun ω => ω.2) (fun ω => xor ω.1 ω.2) ∧
    ¬ (mutualInfoBits pfour (fun ω => ω.1) (fun ω => ω.2) + 2
      < condMutualInfoBits pfour (fun ω => ω.1) (fun ω => ω.2) (fun ω => xor ω.1 ω.2)) :=
  ⟨(net_symbiosis_cost_criterion _ _ _ _ _ (by norm_num)).mp net_symbiosis_cost_nonvacuous.1,
   fun h => net_symbiosis_cost_nonvacuous.2
     ((net_symbiosis_cost_criterion _ _ _ _ _ (by norm_num)).mpr h)⟩

/-- C4: the balances of the three control laws, not three constants, are pairwise distinct. -/
theorem control_balances_distinct :
    balanceBits pdup (fun ω => ω) (fun ω => ω) (fun ω => ω)
      < balanceBits pfour (fun ω => ω) (fun ω => ω.1) (fun ω => ω.2) ∧
    balanceBits pfour (fun ω => ω) (fun ω => ω.1) (fun ω => ω.2)
      < balanceBits pfour (fun ω => xor ω.1 ω.2) (fun ω => ω.1) (fun ω => ω.2) := by
  obtain ⟨h1, h2, h3⟩ := duplicate_and_xor_extremes
  rw [h1, h2, h3]
  norm_num

end Viridis.Run121.Repair
