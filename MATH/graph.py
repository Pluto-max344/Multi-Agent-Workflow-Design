from typing import Literal
import workspace.MATH.workflows.template.operator as operator
import workspace.MATH.workflows.round_5.prompt as prompt_custom
from scripts.async_llm import create_llm_instance


from scripts.evaluator import DatasetType

class Workflow:
    def __init__(
        self,
        name: str,
        llm_config,
        dataset: DatasetType,
    ) -> None:
        self.name = name
        self.dataset = dataset
        self.llm = create_llm_instance(llm_config)
        self.custom = operator.Custom(self.llm)
        self.sc_ensemble = operator.ScEnsemble(self.llm)
        self.programmer = operator.Programmer(self.llm)

    async def __call__(self, problem: str):
        """
        Implementation of the workflow
        """
        solutions = []
        for _ in range(3):
            sol = await self.custom(input=problem, instruction=prompt_custom.MATH_SOLVE_PROMPT)
            solutions.append(sol['response'])
        final = await self.sc_ensemble(solutions=solutions, problem=problem)
        prog_result = await self.programmer(problem=problem, analysis=final['response'])
        verified = await self.custom(input=problem + "\nProposed Solution:\n" + final['response'] + "\nProgrammatic Verification:\n" + prog_result['output'], instruction=prompt_custom.MATH_VERIFY_PROMPT)
        return verified['response'], self.llm.get_usage_summary()["total_cost"]
