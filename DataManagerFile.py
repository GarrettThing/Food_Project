from numpy.f2py.auxfuncs import throw_error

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
        x_axes = 7
        y_axes = 17
        z_axes = 22
        print("axes based on: " + (str(data_set[0][x_axes].replace("Data.","")))
                                + ", " + (str(data_set[0][y_axes].replace("Data.","")))
                                + ", " + (str(data_set[0][z_axes].replace("Data.",""))))

        self.dv3.set_axis_labels(data_set[0][x_axes],
                                 data_set[0][y_axes],
                                 data_set[0][z_axes])


        # data_set_k decides how many random different food items you pull out of the file,
        # if you set it to 7413 it'll get all the data points, if you set more it'll make an error.
        # I still wouldn't try anything at or above 500 because that is a LOT of data and it is slow
        data_set_k = 501
        used_data = []
        i = 0
        if data_set_k > 7413:
            raise Exception("data_set_k is higher than the number of available data points")

        mean_x = 0
        mean_y = 0
        mean_z = 0
        while i < data_set_k:
            random_index = random.randint(1,7413)
            for data in used_data:
                if int(data[2]) == int(data_set[random_index][2]):
                    break
            else:
                used_data.append(data_set[random_index])
                self.dv3.add_data_point((float(used_data[-1][x_axes]),
                                         float(used_data[-1][y_axes]),
                                         float(used_data[-1][z_axes])))
                mean_x += float(used_data[-1][x_axes])
                mean_y += float(used_data[-1][y_axes])
                mean_z += float(used_data[-1][z_axes])
                i += 1

        # getting mean of each axes and "balancing" them to allow spherical attractors,
        # each balanced_n will be multiplied by each data point's n axis to make the varied data sizes more uniform
        mean_x /= data_set_k
        mean_y /= data_set_k
        mean_z /= data_set_k
        largest_mean = max(mean_x,mean_y,mean_z)

        balanced_x = largest_mean/mean_x
        balanced_y = largest_mean/mean_y
        balanced_z = largest_mean/mean_z
        print("balanced_x = " + str(balanced_x) +
              " balanced_y = " + str(balanced_y) +
              " balanced_z = " + str(balanced_z))


        # note: this is how you'll be changing the color of a data point.
        self.dv3.update_data_point_at_index_to_color(0, 2)

        # TODO: here is where you should add the attractors that you wish to display (if any). These attractors have
        #       windows around them, with a radius set in DataVisualizer3d.

        self.iteration_counter = 0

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

        # TODO: here is where you will execute a step of your algorithm.

if __name__ == "__main__":
    manager = DataManager()
    manager.start()