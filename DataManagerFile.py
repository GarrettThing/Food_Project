import math
from os.path import curdir

from numpy.f2py.auxfuncs import throw_error
from sqlalchemy.testing.exclusions import closed

from DataVisualizer3D import DataVisualizer3d
import csv
import random

class DataManager:
    def __init__(self):
        self.dv3 = DataVisualizer3d()
        self.dv3.set_axis_labels("X - axis title", "Y - axis title", "Z - axis title")

        #  TODO: here is where you would load up your data and send the info to the datavisualizer3d. An example of
        #        data points being added is shown below. (Feel free to delete these examples when you are adding yours.)
        data_set = []
        with open('food.csv', newline='') as csvfile:
            csvreader = csv.reader(csvfile, delimiter=',', quotechar='"')
            for row in csvreader:
                data_set.append(row)
                # print(', '.join(row))


        # chooses axis for any value with floats or integers (doesn't work with strings for obvious reasons)
        # some common choices for axes include: Carbohydrates are 7; Fiber is 10;
        #  Protein is 17; Total sugar is 22; Calcium is 33
        # you can find the rest of the values by counting the index of labels in line 1 of food.csv
        self.x_axis = 7
        self.y_axis = 17
        self.z_axis = 22
        print("axes based on: " + (str(data_set[0][self.x_axis].replace("Data.","")))
                                + ", " + (str(data_set[0][self.y_axis].replace("Data.","")))
                                + ", " + (str(data_set[0][self.z_axis].replace("Data.",""))))

        self.dv3.set_axis_labels(data_set[0][self.x_axis],
                                 data_set[0][self.y_axis],
                                 data_set[0][self.z_axis])


        # data_set_k decides how many random different food items you pull out of the file,
        # if you set it to 7413 it'll get all the data points, if you set more it'll make an error.
        # I still wouldn't try anything at or above 500 because that is a LOT of data and it is slow
        data_set_k = 50
        self.used_data = []
        i = 0
        if data_set_k > 7413:
            raise Exception("data_set_k is higher than the number of available data points")

        # A few pieces of information we are grabbing now instead of looping back through the entire list later on.
        mean_x = 0
        mean_y = 0
        mean_z = 0

        max_x = 0
        max_y = 0
        max_z = 0

        while i < data_set_k:
            random_index = random.randint(1,7413)
            data_to_add = data_set[random_index]
            for data in self.used_data:
                if int(data[2]) == int(data_to_add[2]):
                    break
            else:
                self.used_data.append(data_to_add)
                self.dv3.add_data_point((float(data_to_add[self.x_axis]),
                                         float(data_to_add[self.y_axis]),
                                         float(data_to_add[self.z_axis])))
                mean_x += float(data_to_add[self.x_axis])
                mean_y += float(data_to_add[self.y_axis])
                mean_z += float(data_to_add[self.z_axis])

                max_x = max(max_x, float(data_to_add[self.x_axis]))
                max_y = max(max_y, float(data_to_add[self.y_axis]))
                max_z = max(max_z, float(data_to_add[self.z_axis]))
                i += 1

        # getting mean of each axis and "balancing" them to allow spherical attractors,
        # each balanced_n will be multiplied by each data point's n axis to make the varied data sizes more uniform
        mean_x /= data_set_k
        mean_y /= data_set_k
        mean_z /= data_set_k
        largest_mean = max(mean_x,mean_y,mean_z)

        self.balanced_x = largest_mean/mean_x
        self.balanced_y = largest_mean/mean_y
        self.balanced_z = largest_mean/mean_z
        print("balanced_x = " + str(self.balanced_x) +
              " balanced_y = " + str(self.balanced_y) +
              " balanced_z = " + str(self.balanced_z))




        # note: this is how you'll be changing the color of a data point.
        self.dv3.update_data_point_at_index_to_color(0, 2)

        # TODO: here is where you should add the attractors that you wish to display (if any). These attractors have
        #       windows around them, with a radius set in DataVisualizer3d.

        attractor_count_per_axes = 2
        x_div = max_x/attractor_count_per_axes
        y_div = max_y/attractor_count_per_axes
        z_div = max_z/attractor_count_per_axes
        self.attractors = []
        for x in range(attractor_count_per_axes):
            for y in range(attractor_count_per_axes):
                for z in range(attractor_count_per_axes):
                    self.dv3.add_attractor([random.randint(int(x*x_div),int((x+1)*x_div)),
                                            random.randint(int(y*y_div),int((y+1)*y_div)),
                                            random.randint(int(z*z_div),int((z+1)*z_div))])
                    self.attractors.append([random.randint(int(x*x_div),int((x+1)*x_div)),
                                            random.randint(int(y*y_div),int((y+1)*y_div)),
                                            random.randint(int(z*z_div),int((z+1)*z_div))])

        self.att_radius = max(max_x,max_y,max_z)/attractor_count_per_axes * .5 *(min(50/data_set_k,1.5))

        self.iteration_counter = 0

    def balanced_dist(self,attractor:list, data_point_2:list)-> float:
        x_dist = attractor[0] - float(data_point_2[self.x_axis])
        y_dist = attractor[1] - float(data_point_2[self.y_axis])
        z_dist = attractor[2] - float(data_point_2[self.z_axis])
        return math.sqrt(((x_dist*self.balanced_x)**2) +
                         ((y_dist*self.balanced_y)**2) +
                         ((z_dist*self.balanced_z)**2))

    def within_radius(self,attractor:list, data_point:list)-> bool:
        return self.balanced_dist(attractor,data_point) < self.att_radius

    def start(self):
        # Tell the visualizer what method should be called each time it is about to update the graph.
        self.dv3.set_looping_function(self.iterate_loop)

        # Tell the visualizer to begin animating.
        ani = self.dv3.start_animation()



    def iterate_loop(self):
        """
        This method gets called over and over again by the animation loop.
        :return:
        """
        print(self.iteration_counter)
        self.iteration_counter += 1

        scoot = max(10-self.iteration_counter,1)
        i = 0
        stuck = 0
        while i < len(self.attractors):

            #the original attractor, setting the base best as the original
            attractor = self.attractors[i]
            best_att = [0, attractor[0], attractor[1], attractor[2]]
            for data in self.used_data:
                if self.within_radius([attractor[0], attractor[1], attractor[2]], data):
                    best_att[0] += 1

            for x in range(-1,2):
                for y in range(-1,2):
                    for z in range(-1,2):

                        cur_att = [0,
                                   attractor[0] + (x*scoot),
                                   attractor[1] + (y*scoot),
                                   attractor[2] + (z*scoot)]

                        for data in self.used_data:
                            if self.within_radius(
                                    [cur_att[1],cur_att[2],cur_att[3]],
                                    data):
                                cur_att[0] += 1
                        if cur_att[0] > best_att[0]:
                            best_att = cur_att

            if best_att[0] <= 0:
                self.dv3.remove_attractor_at_index(i)
                self.attractors.pop(i)
                i -= 1

            if (best_att[1] + best_att[2] + best_att[3]) == self.attractors[i]:
                stuck += 1

            self.dv3.set_attractor_position(i,[best_att[1],best_att[2],best_att[3]])
            i += 1

        # Attempt at color:
        #
        # for data in range(len(self.used_data)):
        #
        #     closest_att_dist = 10000000000
        #     closest_index = -1
        #     for attractors in range(len(self.attractors)):
        #         cur_dist = self.balanced_dist(list(self.attractors[attractors]), self.used_data[data])
        #         if closest_att_dist > cur_dist:
        #             closest_att_dist = cur_dist
        #             closest_index = attractors
        #     print("attractor index chosen: " + str(closest_index))
        #     self.dv3.update_data_point_at_index_to_color(data, closest_index)
        # print("# of attractors: " + str(len(self.attractors)))
        if stuck == len(self.attractors) and scoot == 1:
            pass
        # TODO: here is where you will execute a step of your algorithm.

if __name__ == "__main__":
    manager = DataManager()
    manager.start()