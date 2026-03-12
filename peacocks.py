import random as r
import math
import matplotlib.pyplot as plt
import sklearn
import numpy
from multiprocessing import Pool


class Peafowl():
    longevity = 10
    memory = []
    def __init__(self, is_male, genes, age):
        self.is_male = is_male
        self.genes = genes
        self.age = age
        # longevity is based on how a bird is ornamental 
        # at some point, less ornaments don't make a bird more resilient
        if genes["ornaments"] < -100:
            self.longevity = 10 - int(-100/30)
        elif is_male == False and genes["ornaments"] > 0:
            self.longevity = 10
        else:
            self.longevity = 10 - int(genes["ornaments"]/30)



def partner_evaluation(ornament_id, attraction):
    x = attraction * ornaments_list[0][ornament_id]
    p = 1 / (1 + math.exp(-x))
    return p
def choose_partner(list_of_partners):
    partner = (-1, 0)
    for element in list_of_partners:
        if peafowls[element[0]].is_male == False and element[1] > partner[1]:
            partner = element
    if partner[0] == -1:
        return None
    else:
        return partner[0] 

def simulation(generations = 1000):
    # creating 100 peafowls with neutral genes
    global peafowls_all_sets
    peafowls_all_sets = []
    global peafowls
    peafowls = []
    for i in range(100):
        peafowls.append(Peafowl(r.randint(0,1), {"ornaments": 0, "attraction to ornaments": 0}, r.randint(0,5))) 


    # running simulation
    for generation in range(generations):

        # death and listing "ornaments" values
        global ornaments_list
        ornaments_list = []
        for this in peafowls:
            this.age += 1
            ornaments_list.append(this.genes["ornaments"])
        peafowls = [this for this in peafowls if this.age <= this.longevity]
        ornaments_list = sklearn.preprocessing.normalize(numpy.array([this.genes["ornaments"] for this in peafowls]).reshape(1,-1), norm="max")

        # simulating interactions between birds
        new_peafowls = []
        for this in [p for p in peafowls if p.is_male == False]:
            # list of potential partners
            others_id_list = [r.choice(range(len(peafowls))) for i in range(8)]
            others_id_list = list(zip(tuple(others_id_list), tuple([partner_evaluation(other_id, this.genes["attraction to ornaments"]) for other_id in others_id_list])))
            # choosing the best one
            partner_id = choose_partner(others_id_list)
            if partner_id is not None:
                partner = peafowls[partner_id]
            if len(peafowls) < 1000:
                # pseudo-Mendelian inheritance with random mutations
                is_male = r.randint(0,1)
                ornaments_allele = r.randint(0,1)
                attraction_to_ornaments_allele = r.randint(0,1)
                if ornaments_allele == True:
                    ornaments = partner.genes["ornaments"] + r.randint(-1,1)
                else:
                    ornaments = this.genes["ornaments"] + r.randint(-1,1)
                if attraction_to_ornaments_allele == True:
                    attraction_to_ornaments = partner.genes["attraction to ornaments"] + r.randint(-1,1)
                else:
                    attraction_to_ornaments = this.genes["attraction to ornaments"] + r.randint(-1,1)
                # new bird
                new_peafowls.append(Peafowl(is_male, {"ornaments": ornaments, "attraction to ornaments": attraction_to_ornaments},0))
        peafowls += new_peafowls
        peafowls_all_sets.append(peafowls)
    return peafowls_all_sets
if __name__ == '__main__':
    cores = 3
    with Pool(cores) as P:
        data_sets = P.map(simulation, [1000]*cores)
        fig, axes = plt.subplots(4, len(data_sets))
        for i, peafowls_all_generations in enumerate(data_sets):
            axes[0][i].set_title("Simulation" + str(i+1))
            axes[0][i].hist([peacock.genes["ornaments"] for peacock in peafowls_all_generations[len(peafowls_all_generations)-1]])
            axes[1][i].hist([peahen.genes["attraction to ornaments"] for peahen in peafowls_all_generations[len(peafowls_all_generations)-1]])
            population_in_all_generations = []
            ornaments_mean_in_all_generations = []
            attraction_mean_in_all_generations = []
            for generation in peafowls_all_generations:
                how_many_males = 0
                how_many_females = 0
                ornaments_sum = 0
                attraction_sum = 0
                for peafowl in generation:

                    if peafowl.is_male == True:
                        ornaments_sum += peafowl.genes["ornaments"]
                        how_many_males += 1
                    else:
                        attraction_sum += peafowl.genes["attraction to ornaments"]
                        how_many_females +=1
                population_in_all_generations.append((how_many_males, how_many_females))
                ornaments_mean_in_all_generations.append(ornaments_sum/len(population_in_all_generations))
                attraction_mean_in_all_generations.append(attraction_sum/len(population_in_all_generations))
            axes[2][i].plot([t for t in range(len(peafowls_all_generations))], population_in_all_generations, lw=1, label=("males", "females"))
            axes[2][i].set_xlabel("generation")
            axes[2][0].set_ylabel("population size")
            axes[2][i].legend()
            axes[3][i].set_xlabel("generation")
            axes[3][0].set_ylabel('"gene strength"')

            axes[3][i].axhline(y=0, color='black', linestyle='-')
            axes[3][i].plot([t for t in range(len(peafowls_all_generations))], ornaments_mean_in_all_generations, lw=1, label="ornaments")
            axes[3][i].plot([t for t in range(len(peafowls_all_generations))], attraction_mean_in_all_generations, lw=1,label="attraction")
            axes[3][i].set_xlim(left=-3,right=200)
            axes[3][i].legend()
    plt.show()
