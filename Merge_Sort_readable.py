
def merge_sort_nums_clean(list):

    for i,item in enumerate(list):
        if isinstance(item,(int,float,complex))==False:
            raise TypeError('This function is only for sorting numbers. Provide a list that only contains numbers.')

    if len(list)>1:
        midIndex = len(list)//2
        leftList = list[:midIndex]
        rightList = list[midIndex:]

        merge_sort_nums_clean(leftList)
        merge_sort_nums_clean(rightList)

        iLeft = iRight = iList = 0


        while iLeft < len(leftList) and iRight < len(rightList):

            if leftList[iLeft] < rightList[iRight]:
                list[iList] = leftList[iLeft]
                iLeft += 1

            elif rightList[iRight] <= leftList[iLeft]:
            # else:
                list[iList] = rightList[iRight]
                iRight += 1

            iList += 1

        while iLeft < len(leftList):
            list[iList] = leftList[iLeft]
            iLeft += 1
            iList += 1

        while iRight < len(rightList):
            list[iList] = rightList[iRight]
            iRight += 1
            iList += 1

    return list



if __name__ == '__main__':
    x = [26,2,45,767,3]
    merge_sort_nums_clean(x)
    print(x)