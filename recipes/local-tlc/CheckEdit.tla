-------------------------- MODULE CheckEdit -------------------------
CONSTANT Preserve
VARIABLES phase, edit, retained
Init == /\ phase = "reviewed" /\ edit = FALSE /\ retained = FALSE
Edit == /\ phase = "reviewed" /\ ~edit
        /\ edit' = TRUE /\ UNCHANGED <<phase, retained>>
Replace == /\ phase = "reviewed"
           /\ phase' = "written" /\ retained' = (edit /\ Preserve)
           /\ UNCHANGED edit
Finish == /\ phase = "written"
          /\ phase' = IF edit THEN "conflict" ELSE "saved"
          /\ UNCHANGED <<edit, retained>>
Done == /\ phase \in {"saved", "conflict"} /\ UNCHANGED <<phase, edit, retained>>
Next == Edit \/ Replace \/ Finish \/ Done
KeepEdit == (edit /\ phase # "reviewed") => retained
NoFalseSuccess == (phase = "saved") => ~edit
======================================================================
