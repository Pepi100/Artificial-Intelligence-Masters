from typing import List, Dict, Tuple, Any, Iterator
from bayes_net import BayesNet, BayesNode
from itertools import product
import numpy as np
from argparse import ArgumentParser, Namespace


def read_samples(file_name: str) -> List[Dict[str, int]]:
    samples = []
    with open(file_name, "r") as handler:
        lines = handler.readlines()
        # read first line of file to get variables in order
        variables = [str(v) for v in lines[0].split()]

        for i in range(1, len(lines)):
            vals = [int(v) for v in lines[i].split()]
            sample = dict(zip(variables, vals))
            samples.append(sample)

    return samples


class MLEBayesNet(BayesNet):
    """
    Placeholder class for the Bayesian Network that will learn CPDs using the frequentist MLE
    """
    def __init__(self, bn_file: str="data/bnet"):
        super(MLEBayesNet, self).__init__(bn_file=bn_file)
        self._reset_cpds()

    def _reset_cpds(self) -> None:
        """
        Reset the conditional probability distributions to a value of 0.5
        The values have to be **learned** from the samples.
        """
        for node_name in self.nodes:
            self.nodes[node_name].cpd["prob"] = 0.5

    def learn_cpds(self, samples: List[Dict[str, int]], alpha: float = 1.0) -> None:

        # TODO
        # Learn each node independently: in a Bayesian network, its CPD depends
        # only on the variable and on the values of that variable's parents.
        for node_name, node in self.nodes.items():
            # BayesNet stores parents in the same order used by the CPD index.
            parent_names = [parent.var_name for parent in node.parent_nodes]

            # A node with no parents has one parent configuration: ().
            # Otherwise, enumerate every binary combination (0/1) of the parents.
            if parent_names:
                parent_assignments = list(
                    product([0, 1], repeat=len(parent_names))
                )
            else:
                parent_assignments = [()]

            # Phase 1: count node=1 and the total number of samples for every
            # parent configuration.  The two integers are [count_one, total].
            counts = {
                assignment: [0, 0]
                for assignment in parent_assignments
            }
            for sample in samples:
                parent_assignment = tuple(
                    sample[parent_name] for parent_name in parent_names
                )
                counts[parent_assignment][1] += 1
                if sample[node_name] == 1:
                    counts[parent_assignment][0] += 1

            # Phase 2: normalize every count using Laplace smoothing.
            for parent_assignment in parent_assignments:
                count_one, total = counts[parent_assignment]
                prob_one = (count_one + alpha) / (total + 2 * alpha)

                # CPD index entries are ordered as
                # (node value, parent 1 value, parent 2 value, ...).
                index_one = (1,) + parent_assignment
                index_zero = (0,) + parent_assignment

                node.cpd.at[index_one, "prob"] = prob_one
                node.cpd.at[index_zero, "prob"] = 1.0 - prob_one



def get_args() -> Namespace:
    arg_parser = ArgumentParser()
    arg_parser.add_argument("-f", "--file",
                            type=str,
                            default="bn_learning",
                            dest="file_name",
                            help="Input file")
    arg_parser.add_argument("-s", "--samplefile",
                            type=str,
                            default="samples_bn_learning",
                            dest="samples_file_name",
                            help="Samples file")
    
    return arg_parser.parse_args()


def main():
    args = get_args()
    table_bn = BayesNet(bn_file=args.file_name)
    mle_bn = MLEBayesNet(bn_file=args.file_name)

    print("Initial params MLE bn:")
    print(mle_bn.pretty_print_str())

    print("========== Frequentist MLE ==========")
    samples = read_samples(args.samples_file_name)
    mle_bn.learn_cpds(samples)

    print("Reference BN")
    print(table_bn.pretty_print_str())


    print("MLE BayesNet after learning CPDs")
    print(mle_bn.pretty_print_str())


if __name__ == "__main__":
    main()
