import math

# Function for undertaking merge sort on a given array unordered list
def merge_sort_nums(array):

    for i,x in enumerate(array):
        if not isinstance(x,(float,int,complex)):
            raise ValueError('Array contains non-number data types. This function is for ordering numbers only.')

    if len(array) == 1:
        return array

    elif len(array) > 1:

        # Separate lists from scratch
        # Initialise variables
        fstItemLen = len(array)
        sepLists = []
        sepLists.append(array)

        # Keep going if first array still has more than 1 entry
        while fstItemLen > 1:

            # Reset temp holding array
            sepListsTmp = []

            # For each array, find the middle index and append the two parts to the temp array
            for i,arr in enumerate(sepLists):
                midIndex = math.ceil(len(sepLists[i])/2)

                sepListsTmp.append(arr[:midIndex])

                # If array is already a single entry, don't add it twice
                if len(sepLists[i]) > 1:
                    sepListsTmp.append(arr[midIndex:])

            # Put the temp set of arrays back into the main output variable
            sepLists = sepListsTmp
            fstItemLen = len(sepLists[0])

        # *************Merge arrays in ascending order*************

        sortedList = []
        sortedList = sepLists

        while fstItemLen < len(sepLists):

            sortedListTmp = []

            for x in list(range(len(sortedList)))[::2]:

                # Add the last entry from sorted list
                if x+1 == len(sortedList):
                    sortedListTmp.append(sortedList[x])

                else:
                    list1 = sortedList[x]
                    list2 = sortedList[x+1]
                    indexL1 = 0
                    indexL2 = 0
                    tmp = []

                    while indexL1 < len(list1) or indexL2 < len(list2):
                        while indexL1 < len(list1) and indexL2 < len(list2):

                            if list1[indexL1] < list2[indexL2]:
                                tmp.append(list1[indexL1])
                                indexL1 += 1

                            elif list2[indexL2] <= list1[indexL1]:
                                tmp.append(list2[indexL2])
                                indexL2 += 1

                        if indexL1 < len(list1):
                            tmp.append(list1[indexL1])
                            indexL1 += 1

                        if indexL2 < len(list2):
                            tmp.append(list2[indexL2])
                            indexL2 += 1

                    sortedListTmp.append(tmp)

            sortedList = sortedListTmp
            fstItemLen = len(sortedList[0])


        return sortedList[0]

    else:
        raise ValueError('List length was zero.')

if __name__ == '__main__':
    # test
    x = [46,7,8,23,65,8,6]
    y = []
    z = 9
    hg = merge_sort_nums(x)
    print(hg)